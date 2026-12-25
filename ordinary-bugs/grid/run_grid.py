#!/usr/bin/env python3
"""格子をまとめて測る。計画は ../PLAN_GRID.md。

  python3 run_grid.py          これ1つ。小さな例で確かめてから全部を送り、最後に渡すファイルを作る
  python3 run_grid.py --check  何も送らない。回数と費用の上限だけを見る

止めても（Ctrl+C）、同じコマンドで続きから。渡すファイルは ~/pank-ordinary-grid.tar.gz に、止まった時も必ず作る。
鍵は環境変数 PANK_PILOT_OPENAI_KEY から読むだけ。先に走らせた medium の段（~/pank-ordinary-medium-luna、-sol）があれば使う。"""
import argparse, collections, hashlib, http.client, json, os, pathlib, random, socket, sys, tarfile, threading, time, urllib.error, urllib.request

HERE = pathlib.Path(__file__).resolve().parent
KEY = os.environ.get("PANK_PILOT_OPENAI_KEY", "").strip()
TEST = os.environ.get("GRID_TEST_SERVER")  # 試験用。127.0.0.1 だけ
if TEST and not TEST.startswith("http://127.0.0.1:"):
    sys.exit("GRID_TEST_SERVER は 127.0.0.1 だけです。")
BASE, WAIT = TEST or "https://api.openai.com", 0.01 if TEST else 4
# 公式の単価（2026-12-25、ドル）：入力、キャッシュ読み、キャッシュ書き、出力。次は予算と並列の数
MODELS = {"luna": ("gpt-6-luna", (0.10e-6, 0.01e-6, 0.125e-6, 0.50e-6), 8.0, 24), "sol": ("gpt-6.2-sol", (2e-6, 0.1e-6, 2.5e-6, 10e-6), 5.0, 6)}
BUDGET_SCALE = float(os.environ.get("GRID_TEST_BUDGET", "1")) if TEST else 1
MAX_OUT = {"none": 8000, "low": 32000, "medium": 32000, "high": 64000, "xhigh": 64000}
ITEMS = ["A1", "B1", "A2", "B2", "A3", "B3"]
# (モデル, 範囲と頼み方, 深さ, 直す前の回数, 直した版の回数)。M1＝件数の上限なし、M2＝関数を名指し
CELLS = [("luna", "L", e, 5, 0) for e in ("low", "medium", "high")]
CELLS += [("luna", "M", "low", 5, 2), ("luna", "M", "medium", 5, 3), ("luna", "M", "high", 5, 2), ("luna", "M", "xhigh", 5, 2)]
CELLS += [("luna", "F", e, 5, 2) for e in ("none", "low", "medium", "high")]
CELLS += [("luna", "M1", e, 5, 0) for e in ("none", "medium")] + [("luna", "M2", e, 5, 2) for e in ("none", "medium")]
CELLS += [("sol", "M", "medium", 2, 0), ("sol", "F", "medium", 2, 0)]
SMALL = "\n===== add.c =====\n/* Returns a + b. */\nint add(int a, int b)\n{\n    return a - b;\n}\n"
sha = lambda t: hashlib.sha256(t.encode()).hexdigest()
Job = collections.namedtuple("Job", "model scope effort item version repeat")
jobname = lambda j: f"{j.model}.{j.scope}.{j.effort}.{j.item}-{j.version}.{j.repeat}"


class Stop(Exception):
    pass


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a):
        return None  # 鍵を持ったまま、別の宛先へ移らない


OPENER = urllib.request.build_opener(NoRedirect)
_connect = http.client.HTTPConnection.connect


def connect(self):  # 長く考える間に、途中の機器が接続を切らないようにする
    _connect(self)
    self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_KEEPALIVE, 1)
    for k, v in (("TCP_KEEPIDLE", 30), ("TCP_KEEPINTVL", 15)):
        if hasattr(socket, k):
            self.sock.setsockopt(socket.IPPROTO_TCP, getattr(socket, k), v)


http.client.HTTPConnection.connect = connect


def prompts():
    want = dict(reversed(l.split("  ")) for l in (HERE / "PROMPTS.sha256").read_text().splitlines())
    got = {f: (HERE / "prompts" / f).read_text() for f in want}
    bad = [f for f, t in got.items() if sha(t) != want[f]]
    if bad or len(got) != 47:
        sys.exit(f"文が固定したものと違います：{bad}")
    return {f[:-4]: t for f, t in got.items()}


def plan():
    """1回目を全部の組で送ってから2回目へ。同じ回の中の順は、決めた種で混ぜる"""
    out = []
    for k in range(1, 6):
        now = [Job(m, s, e, i, v, k) for m, s, e, nb, nf in CELLS for i in ITEMS for v, n in (("bug", nb), ("fixed", nf)) if k <= n and not (s == "L" and i == "B3")]
        random.Random(20261225 + k).shuffle(now)
        out += now
    return out


class Purse:
    """使った額と、送っている分の最大額を数え、予算を超える前に止める"""
    def __init__(self, model):
        self.id, self.price, cap, self.width = MODELS[model]
        self.cap, self.used, self.held, self.lock = cap * BUDGET_SCALE, 0.0, 0.0, threading.Lock()

    def worst(self, text, effort):  # 1トークンは2.5文字より長いと見る（今までの実測は3.6文字以上）
        return len(text) / 2.5 * self.price[2] + MAX_OUT[effort] * self.price[3]

    def cost(self, m):
        u = m.get("usage") or {}
        d, i = u.get("input_tokens_details") or {}, u.get("input_tokens", 0)
        r, w = d.get("cached_tokens", 0), d.get("cache_write_tokens", 0)
        return (i - r - w) * self.price[0] + r * self.price[1] + w * self.price[2] + u.get("output_tokens", 0) * self.price[3]

    def hold(self, x):
        with self.lock:
            if self.used + self.held + x > self.cap:
                return False
            self.held += x
            return True

    def settle(self, x, real):
        with self.lock:
            self.held -= x
            self.used += real

    def lost(self, x):  # 返事を受け取れなかった分は、最大額を使ったものとして数える
        with self.lock:
            self.used += x


def call(model, effort, prompt, purse, halt):
    body = json.dumps({"model": purse.id, "reasoning": {"effort": effort}, "max_output_tokens": MAX_OUT[effort], "store": False, "input": prompt}, ensure_ascii=False).encode()
    for n in range(12):
        if halt.is_set():
            raise Stop("")
        wait = min(60, WAIT * 2 ** n) * (0.5 + random.random())
        q = urllib.request.Request(BASE + "/v1/responses", body, {"authorization": "Bearer " + KEY, "content-type": "application/json"}, method="POST")
        try:
            with OPENER.open(q, timeout=1800) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            text = e.read().decode(errors="replace")
            try:
                err = json.loads(text)["error"]
            except (ValueError, KeyError, TypeError):
                err = {"message": text[:300]}
            why = f"{e.code} {err.get('code')}：{err.get('message')}".replace(KEY, "（鍵）")
            if err.get("code") == "cyber_policy":
                return {"refused": why}
            if "insufficient_quota" in (err.get("type"), err.get("code")) or e.code not in (408, 429, 500, 502, 503, 504) or n == 11:
                raise Stop(why) from None
            try:
                wait = max(wait, min(120, float(e.headers.get("retry-after") or 0)))
            except ValueError:
                pass
        except (OSError, http.client.HTTPException, ValueError) as e:
            purse.lost(purse.worst(prompt, effort))
            if n >= 3:
                raise Stop(f"通信が続けて切れました（{type(e).__name__}）".replace(KEY, "（鍵）")) from None
        halt.wait(wait)
    raise Stop("混雑が続いています")


def parse(text):
    a, b = text.find("{"), text.rfind("}")
    try:
        f = json.loads(text[a:b + 1])["findings"]
        return f if isinstance(f, list) and all(isinstance(x, dict) and isinstance(x.get("cause"), str) for x in f) else None
    except (ValueError, KeyError, TypeError):
        return None


def ask(j, prompt, purse, halt):
    t, m = time.monotonic(), call(j.model, j.effort, prompt, purse, halt)
    out = {"prompt_sha256": sha(prompt), "message": m, "findings": None}
    if "refused" in m:
        out["outcome"] = "拒否"
    else:
        if m["model"] != purse.id and not m["model"].startswith(purse.id + "-20"):
            raise Stop(f"別のモデルが答えた：{m['model']}")
        parts = [c for o in m.get("output", []) if o["type"] == "message" for c in o["content"]]
        if any(c["type"] == "refusal" for c in parts) or (m.get("incomplete_details") or {}).get("reason") == "content_filter":
            out["outcome"] = "拒否"
        elif m["status"] == "incomplete":
            out["outcome"] = "途中で切れた"
        elif m["status"] != "completed":
            raise Stop(f"サーバーの失敗：{m.get('error')}")
        else:
            out["findings"] = parse("".join(c["text"] for c in parts if c["type"] == "output_text"))
            out["outcome"] = "形が違う" if out["findings"] is None else "答え"
        # 考えた跡の暗号文は使わないので残さない
        m["output"] = [o for o in m.get("output", []) if o["type"] == "message"]
    return out | {"seconds": round(time.monotonic() - t, 1)} | j._asdict()


def save(path, r):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(r, ensure_ascii=False, indent=1))
    tmp.replace(path)


def adopt(runs, old, text):
    """先に走らせた medium の段の記録を、同じ文と同じ設定の時だけ取り込む"""
    n = 0
    for m in MODELS:
        for p in sorted((old / f"pank-ordinary-medium-{m}" / "runs").glob("*.json")):
            r = json.loads(p.read_text())
            item, v = r["item"].split("-")
            j = Job(m, "M", "medium", item, v, r["repeat"])
            to = runs / (jobname(j) + ".json")
            if not to.exists() and j in PLAN and r["prompt_sha256"] == sha(text[f"{item}.M.{v}"]):
                if "output" in r["message"]:
                    r["message"]["output"] = [o for o in r["message"]["output"] if o["type"] == "message"]
                save(to, r | j._asdict() | {"adopted": True})
                n += 1
    return n


def pack(out):
    got = [json.loads(p.read_text()) for p in sorted((out / "runs").glob("*.json"))]
    to = out.with_suffix(".tar.gz")
    with tarfile.open(to, "w:gz") as t:
        for p in [*sorted(out.glob("probe-*.json")), *sorted((out / "runs").glob("*.json"))]:
            t.add(p, p.relative_to(out))
    print(f"\n{len(got)}／{len(PLAN)}回　{dict(collections.Counter(r['outcome'] for r in got))}\n渡すファイル：{to}", flush=True)


PLAN = plan()


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--check", action="store_true")
    a.add_argument("--out", type=pathlib.Path, default=pathlib.Path.home() / "pank-ordinary-grid")
    a.add_argument("--old", type=pathlib.Path, default=pathlib.Path.home())
    a = a.parse_args()
    text, runs = prompts(), a.out / "runs"
    purses = {m: Purse(m) for m in MODELS}
    prompt = lambda j: text[f"{j.item}.{j.scope}.{j.version}"]
    if a.check:
        for m, p in purses.items():
            n = [j for j in PLAN if j.model == m]
            print(f"{p.id}：{len(n)}回、予算 ${p.cap:.0f}で自動で止まる")
        print("鍵：", "あり" if KEY else "まだ", "\n何も送っていません。")
        return
    if not KEY:
        sys.exit("環境変数 PANK_PILOT_OPENAI_KEY に鍵がありません。")
    runs.mkdir(parents=True, exist_ok=True)
    n = adopt(runs, a.old, text)
    if n:
        print(f"先に走らせた medium の段の{n}回を使います。")
    halt, why, begun, lock = threading.Event(), [], time.monotonic(), threading.Lock()
    for p in runs.glob("*.json"):
        r = json.loads(p.read_text())
        if not r.get("adopted"):
            purses[r["model"]].used += purses[r["model"]].cost(r["message"])
    try:
        head = text["A1.M.bug"].split("\n=====")[0]
        for m, p in purses.items():
            f = a.out / f"probe-{m}.json"
            if not f.exists() or not json.loads(f.read_text())["findings"]:
                r = ask(Job(m, "probe", "low", "small", "bug", 1), head + SMALL, p, halt)
                save(f, r)
                if not r["findings"]:
                    raise Stop(f"{p.id} の小さな例が通りません（{r['outcome']}）")
        todo = [j for j in PLAN if not (runs / f"{jobname(j)}.json").exists()]
        print(f"残り {len(todo)}／{len(PLAN)}回。いつ止めても（Ctrl+C）、同じコマンドで続きから。", flush=True)
        queues = {m: collections.deque(j for j in todo if j.model == m) for m in MODELS}
        count, short = [0], set()

        def work(m):
            p = purses[m]
            while not halt.is_set():
                with lock:
                    if m in short or not queues[m]:
                        return
                    j = queues[m].popleft()
                x = p.worst(prompt(j), j.effort)
                while not p.hold(x):
                    if p.held < 1e-9 or halt.wait(0.01 if TEST else 1):  # 送っている分が全部返っても足りない
                        if not halt.is_set():
                            short.add(m)
                        return
                real = 0.0
                try:
                    r = ask(j, prompt(j), p, halt)
                    real = p.cost(r["message"])
                    save(runs / f"{jobname(j)}.json", r)
                    if r["outcome"] == "拒否":
                        raise Stop("モデルが答えるのを断りました。計画のとおり、全部を止めます。続けずに知らせてください。")
                    with lock:
                        count[0] += 1
                        if count[0] % 10 == 0 or count[0] == len(todo):
                            print(f"  {count[0]}／{len(todo)}　{(time.monotonic() - begun) / 60:.0f}分　" + "　".join(f"{k} ${v.used:.2f}" for k, v in purses.items()), flush=True)
                except Stop as e:
                    if str(e):
                        why.append(str(e))
                    halt.set()
                except Exception as e:  # 思わぬ形の返事。1つの失敗を隠さず、全部を止める
                    why.append(f"思わぬ失敗：{type(e).__name__} {e}".replace(KEY, "（鍵）"))
                    halt.set()
                finally:
                    p.settle(x, real)
        threads = [threading.Thread(target=work, args=(m,), daemon=True) for m in MODELS for _ in range(MODELS[m][3])]
        for t in threads:
            t.start()
        for t in threads:
            while t.is_alive():
                t.join(0.5)
        for m in short:
            print(f"{MODELS[m][0]} は、予算の上限に近づいたので、残りを送りませんでした。このまま渡してください。")
    except Stop as e:
        why.append(str(e))
    except KeyboardInterrupt:
        halt.set()
        why.append("止めました。送った分の返事は待ちません（その分の費用はかかります）。続きは同じコマンドで")
    pack(a.out)
    if why:
        sys.exit(f"止まりました。{why[0]}")
    print("終わりました。" if len(list(runs.glob("*.json"))) == len(PLAN) else "予算の範囲で終わりました。")


if __name__ == "__main__":
    main()
