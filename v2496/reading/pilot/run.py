#!/usr/bin/env python3
"""AIの読解の予備（Cだけ、54回）を、Claude APIの Message Batches（半額）で走らせる。Python 3 の標準ライブラリだけ。

  python3 run.py check    何も送らない。渡す文のSHA-256と、費用の上限を確かめる
  python3 run.py probe    題材と無関係な小さな例を1回だけ送る（数円）
  python3 run.py pilot    54回を1度に出し、終わるまで待つ。止めても、同じコマンドで続きから
  python3 run.py score    何も送らない。採点して、本番へ進むかを出す

鍵は、環境変数 PANK_PILOT_KEY から読むだけ。記録にも画面にも出さない。
記録は OUT（既定は ~/pank-reading-pilot）に置く。"""
import argparse, collections, datetime, hashlib, json, os, pathlib, random, re, statistics, sys, tarfile, time, urllib.error, urllib.request

HERE = pathlib.Path(__file__).resolve().parent
MODEL, EFFORT, MAX_OUTPUT, REPEATS, LINE = "claude-opus-5-6", "medium", 16000, 3, 0.20
VERSION, IN, OUT, LIMIT = "2026-10-21", 4e-6, 20e-6, 15  # 単価は2026-12-25の一覧（ドル）。Batches は半額。LIMIT は費用の上限（ドル）
NOTE = "表の単価の半額で計算"
KEY = os.environ.get("PANK_PILOT_KEY", "").strip()
TEST = os.environ.get("PILOT_TEST_SERVER")  # 偽のサーバーで試す時だけ。外の宛先は受け付けない
assert not TEST or re.fullmatch(r"http://127\.0\.0\.1:\d+", TEST), TEST
BASE = TEST or "https://api.anthropic.com"
WAIT = 0.2 if TEST else 30

sha = lambda b: hashlib.sha256(b).hexdigest()
now = lambda: datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
cost = lambda i, o: (i * IN + o * OUT) / 2


def save(path, data):
    """書き終えてから名前を付ける。途中で止めても、壊れた記録が残らない"""
    text = json.dumps(data, ensure_ascii=False, indent=1)
    assert not KEY or KEY not in text
    tmp = path.with_suffix(".tmp")
    tmp.write_text(text)
    tmp.rename(path)


def materials():
    """渡す文を読み、固定した SHA-256 と違えば止める"""
    want = dict(reversed(x.split("  ")) for x in (HERE / "PROMPTS.sha256").read_text().splitlines())
    got = {n: sha((HERE / n).read_bytes()) for n in want}
    if got != want or len(want) != 19:
        sys.exit("渡す文が、固定したSHA-256と違います。取り直してください。")
    return {n: (HERE / n).read_text() for n in want}


def parse(text, functions=None):
    """答えの文からJSONを取り出し、schema.json の形かを調べる。形が違えば None"""
    text = text.strip()
    fence = re.fullmatch(r"```(?:json)?\s*\n(.*)\n```", text, re.S)
    try:
        a = json.loads(fence[1] if fence else text)
    except ValueError:
        return None
    schema = json.loads((HERE.parent / "schema.json").read_text())

    def fits(v, s):
        if s["type"] == "object":
            return isinstance(v, dict) and set(v) == set(s["required"]) and all(fits(v[k], x) for k, x in s["properties"].items())
        if s["type"] == "array":
            return isinstance(v, list) and all(fits(x, s["items"]) for x in v)
        return isinstance(v, str) and v in s.get("enum", [v])
    return a if fits(a, schema) else None


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a):
        return None  # 鍵を、別の宛先へ送らない


OPENER = urllib.request.build_opener(NoRedirect, *([urllib.request.ProxyHandler({})] if TEST else []))


class Refused(Exception):
    """サーバーが断った（作られていない、課金されていない）"""


def call(method, path, body=None, tries=1):
    if not KEY:
        sys.exit("環境変数 PANK_PILOT_KEY に鍵がありません。README の手順で入れてください。")
    data = None if body is None else json.dumps(body, ensure_ascii=False).encode()
    for n in range(tries):
        q = urllib.request.Request(BASE + path, data, {"x-api-key": KEY, "anthropic-version": VERSION, "content-type": "application/json"}, method=method)
        try:
            with OPENER.open(q, timeout=600) as r:
                return r.read().decode()
        except urllib.error.HTTPError as e:
            text = e.read().decode(errors="replace")
            try:
                text = json.loads(text)["error"]["message"]
            except (ValueError, KeyError, TypeError):
                pass
            text = f"{e.code}：{text[:500]}".replace(KEY, "（鍵）")
            if e.code not in (408, 429, 500, 502, 503, 504, 529) or n + 1 == tries:
                raise (Refused if e.code < 500 and e.code != 408 or e.code == 529 else ConnectionError)(text) from None
        except OSError as e:
            if n + 1 == tries:
                raise ConnectionError(str(e).replace(KEY, "（鍵）")) from None
        time.sleep(min(60, WAIT * 2 ** n))


def params(prompt, system):
    return {"model": MODEL, "max_tokens": MAX_OUTPUT, "thinking": {"type": "adaptive"}, "output_config": {"effort": EFFORT}, "system": system, "messages": [{"role": "user", "content": prompt}]}


def judge(m):
    """返ってきたメッセージ1つの扱い"""
    if m["model"] != MODEL:
        return {"state": "invalid", "why": f"別のモデルが答えた：{m['model']}"}
    stop = m["stop_reason"]
    if stop != "end_turn":
        return {"state": "done", "outcome": {"refusal": "拒否", "max_tokens": "途中で切れた"}.get(stop, f"終わり方が違う（{stop}）"), "answer": None}
    answer = parse("".join(b["text"] for b in m["content"] if b["type"] == "text"))
    return {"state": "done", "outcome": "答え" if answer else "形が違う", "answer": answer}


def usage(r):
    u = r["message"]["usage"]
    return sum(u.get(k) or 0 for k in ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens")), u.get("output_tokens") or 0


def check():
    files = materials()
    n = sum(len(v) + len(files["SYSTEM.txt"]) for k, v in files.items() if k.startswith("prompts/"))
    print("渡す文：18個と、共通の指示1個。SHA-256は、固定したものと同じ。")
    print(f"長さ：1回の平均 {n // 18:,}文字")
    print(f"費用の上限：約${cost(n * REPEATS, MAX_OUTPUT * 54):.1f}（1文字1トークン、全部が出力の上限まで行った時）。ふつうは${cost(n * REPEATS, 4000 * 54):.0f}前後の見込み")
    print("鍵（PANK_PILOT_KEY）：", "あり" if KEY else "まだ")
    print("ここまで、何も送っていません。")


def probe(out):
    files = materials()
    text = (HERE / "PROBE.txt").read_text()
    print("題材と無関係な例を1回だけ送ります。")
    try:
        m = json.loads(call("POST", "/v1/messages", params(text, files["SYSTEM.txt"])))
    except (Refused, ConnectionError) as e:
        sys.exit(f"送れませんでした。{e}")
    r = {"at": now(), "prompt_sha256": sha(text.encode()), "message": m} | judge(m)
    save(out / "probe.json", r)
    i, o = usage(r)
    print(f"{r.get('outcome') or r['why']}　入力 {i:,}　出力 {o:,}トークン")
    if not r.get("answer"):
        sys.exit(f"合格していません。{out / 'probe.json'} をTrack Vに渡してください。")
    print("合格。次は `python3 run.py pilot` です。")


def plan():
    """54回の順番。3周に分け、周ごとに無作為に並べる"""
    r, rows = random.Random(2496), []
    names = sorted(p.stem for p in (HERE / "prompts").glob("*.txt"))
    for k in range(REPEATS):
        r.shuffle(names)
        rows += [(n, k) for n in names]
    return rows


def submit(out, files, todo, state):
    """残りを1つのまとまりとして出す。出した直後に切れても、2重に出さない"""
    path = out / "state.json"
    if "sending" in state:  # 前回、出した返事を受け取れていない。サーバーに届いていれば、それを使う（PCの時計のずれを1日まで許す）
        since = (datetime.datetime.fromisoformat(state["sending"]) - datetime.timedelta(days=1)).isoformat()
        found = [b for b in json.loads(call("GET", "/v1/messages/batches?limit=100", tries=5))["data"]
                 if b["created_at"][:19] >= since[:19] and sum(b["request_counts"].values()) == len(todo) and b["id"] not in state["batches"]]
        if len(found) > 1:
            sys.exit("前回出したまとまりが、どれか決められません。Track Vに知らせてください。")
        if found:
            state["batches"].append(found[0]["id"])
            del state["sending"]
            save(path, state)
            return found[0]["id"]
    system = files["SYSTEM.txt"]
    size = {n: json.loads(call("POST", "/v1/messages/count_tokens", {k: v for k, v in params(files[f"prompts/{n}.txt"], system).items() if k != "max_tokens"}, tries=5))["input_tokens"] for n in sorted({n for n, _ in todo})}
    top = cost(sum(size[n] for n, _ in todo), MAX_OUTPUT * len(todo))
    print(f"入力：1回の平均 {sum(size[n] for n, _ in todo) / len(todo):,.0f}トークン。この{len(todo)}回の費用は、どんなに多くても約${top:.1f}")
    if top > LIMIT:
        sys.exit(f"上限の${LIMIT}を超えるので、出しません。Track Vに知らせてください。")
    state["input_tokens"] = size
    state["sending"] = now()
    save(path, state)
    try:
        b = json.loads(call("POST", "/v1/messages/batches", {"requests": [{"custom_id": f"{n}_{k}", "params": params(files[f"prompts/{n}.txt"], system)} for n, k in todo]}))
    except Refused:
        del state["sending"]
        save(path, state)
        raise
    del state["sending"]
    state["batches"].append(b["id"])
    save(path, state)
    return b["id"]


def pilot(out):
    files, runs, path = materials(), out / "runs", out / "state.json"
    if not (out / "probe.json").exists() or not json.loads((out / "probe.json").read_text()).get("answer"):
        sys.exit("先に `python3 run.py probe` を通してください。")
    runs.mkdir(exist_ok=True)
    state = json.loads(path.read_text()) if path.exists() else {"batches": [], "read": []}
    todo = [(n, k) for n, k in plan() if not (runs / f"{n}.{k}.json").exists()]
    if not todo:
        sys.exit("54回は終わっています。`python3 run.py score` へ。")
    try:
        waiting = [b for b in state["batches"] if b not in state["read"]]
        batch = waiting[0] if waiting else submit(out, files, todo, state)
        print(f"待っています（{batch}）。ふつう1時間以内、最長24時間。止めても（Ctrl+C）、サーバー側では進み、同じコマンドで続きから受け取れます。", flush=True)
        last = None
        while True:
            b = json.loads(call("GET", f"/v1/messages/batches/{batch}", tries=8))
            if b["processing_status"] == "ended":
                break
            if b["request_counts"] != last:
                last = b["request_counts"]
                print(f"  {now()[11:16]} UTC　処理中 {last['processing']}", flush=True)
            time.sleep(WAIT)
        lines = call("GET", f"/v1/messages/batches/{batch}/results", tries=8).splitlines()
    except KeyboardInterrupt:
        sys.exit("\n止めました。続きは同じコマンドで。")
    except (Refused, ConnectionError) as e:
        sys.exit(f"止まりました。{e}\n残高の不足や上限なら、直してから同じコマンドで続けてください。")
    left, bad = [], []
    for line in filter(str.strip, lines):
        got = json.loads(line)
        n, k = got["custom_id"].rsplit("_", 1)
        r = {"item": n, "repeat": int(k), "batch": batch, "prompt_sha256": sha(files[f"prompts/{n}.txt"].encode()), "system_sha256": sha(files["SYSTEM.txt"].encode())}
        if got["result"]["type"] == "succeeded":
            r |= {"message": got["result"]["message"]} | judge(got["result"]["message"])
        else:
            r |= {"state": "not_run", "why": got["result"]}
        if r["state"] == "done":
            save(runs / f"{n}.{k}.json", r)
        else:
            (bad if r["state"] == "invalid" else left).append(r)
            with open(out / "not_run.jsonl", "a") as f:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
    if bad:
        sys.exit(f"条件が計画と違うので止めました（{bad[0]['why']}）。not_run.jsonl をTrack Vに渡してください。")
    state["read"].append(batch)
    save(path, state)
    todo = [x for x in plan() if not (runs / f"{x[0]}.{x[1]}.json").exists()]
    if todo:
        why = collections.Counter(r["why"].get("error", {}).get("error", {}).get("message") or r["why"]["type"] for r in left)
        sys.exit(f"{len(todo)}回が「未実行」です（課金なし）：{dict(why)}\n同じコマンドで、残りだけを出し直します。")
    print("54回が終わりました。次は `python3 run.py score` です。")


def score(out):
    materials()
    sys.path.insert(0, str(HERE.parent))
    from items import THEMES
    from score import grade
    where = {i["id"]: (t, i) for t in THEMES.values() for i in t["items"]}
    got = [json.loads(p.read_text()) for p in sorted((out / "runs").glob("*.json"))]
    cells, empty, lines = collections.defaultdict(list), collections.Counter(), []
    for r in got:
        if r["answer"] is None:
            empty[r["outcome"]] += 1
            continue
        g = grade(*where[r["item"]], r["answer"], "c", 1, False)
        cells[r["item"]].append(g)
    lines.append("項目\t重大度\t答えた回数\t見逃した回数\t惜しい\t誤警報")
    for i in sorted(where):
        if i in cells:
            c = cells[i]
            lines.append(f"{i}\t{where[i][1]['severity']}\t{len(c)}\t{sum(x['missed'] for x in c)}\t{sum(x['near'] for x in c)}\t{sum(x['false_alarms'] for x in c)}")
    for s in (1, 2):
        by = {i: statistics.fmean(x["missed"] for x in c) for i, c in cells.items() if where[i][1]["severity"] == s}
        theme = collections.defaultdict(list)
        for i, m in by.items():
            theme[i[:2]].append(m)
        if by:
            lines.append(f"重大度{s}の見逃し（項目の平均）\t{statistics.fmean(by.values()):.0%}\t題材ごと\t" + " ".join(f"{t}:{statistics.fmean(v):.0%}" for t, v in sorted(theme.items())))
    lines.append("答えなし\t" + ("、".join(f"{k} {v}" for k, v in empty.items()) or "0"))
    tokens = [usage(r) for r in got]
    if tokens:
        lines.append(f"入力トークン（中央値、合計）\t{statistics.median(a for a, _ in tokens):.0f}\t{sum(a for a, _ in tokens)}")
        lines.append(f"出力トークン（中央値、合計）\t{statistics.median(b for _, b in tokens):.0f}\t{sum(b for _, b in tokens)}")
        lines.append(f"費用の目安\t${cost(*map(sum, zip(*tokens))):.2f}（{NOTE}。正しい額はConsoleで）")
    if len(got) < len(plan()):
        lines.append(f"まだ {len(got)}／{len(plan())}回。判定は、全部終わってから。")
    else:
        ones = [statistics.fmean(x["missed"] for x in c) for i, c in cells.items() if where[i][1]["severity"] == 1]
        rate = statistics.fmean(ones) if ones else 0
        lines.append(f"判定\t重大度1の見逃しは {rate:.0%}。" + ("20%以上なので、このままの大きさで本番へ進める" if rate >= LINE else "20%未満なので、誤りは変えず、周りのコードを増やしてもう一度（2回まで）"))
    (out / "score.tsv").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    if len(got) == len(plan()):
        with tarfile.open(str(out) + "-result.tar.gz", "w:gz") as t:
            for p in [*sorted((out / "runs").glob("*.json")), *(out / n for n in ("score.tsv", "probe.json", "state.json", "not_run.jsonl"))]:
                if p.exists():
                    t.add(p, p.relative_to(out))
        print(f"Track Vに渡すもの：{out}-result.tar.gz")


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("what", choices=["check", "probe", "pilot", "score"])
    a.add_argument("--out", type=pathlib.Path, default=pathlib.Path.home() / "pank-reading-pilot")
    a = a.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    check() if a.what == "check" else {"probe": probe, "pilot": pilot, "score": score}[a.what](a.out)
