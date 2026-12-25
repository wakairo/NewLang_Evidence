#!/usr/bin/env python3
"""不具合を知らないモデルに、Cの関数をPankへ移させる。計画は ../PLAN.md、手順は README.md。

  python3 run.py --check        何も送らない。回数と、予算の上限だけを見る
  python3 run.py small          先に小さく：安いモデルで、メモリの12件を1回ずつ移させる
  python3 run.py main           本番：80回。small で半分より多くが移植不能なら、始めずに止まる

止めても（Ctrl+C）、同じコマンドで続きから。渡すファイルは ~/pank-migrate.tar.gz に、止まった時も作る。
鍵は環境変数 PANK_PILOT_OPENAI_KEY から読むだけで、隔離した場所（Docker）にもファイルにも渡さない。"""
import argparse, collections, http.client, json, os, pathlib, random, re, shutil, subprocess, sys, tarfile, threading, time, urllib.error, urllib.request

HERE = pathlib.Path(__file__).resolve().parent
KEY = os.environ.get("PANK_PILOT_OPENAI_KEY", "").strip()
TEST = os.environ.get("MIGRATE_TEST_SERVER")  # 試験用。127.0.0.1 だけ
if TEST and not TEST.startswith("http://127.0.0.1:"):
    sys.exit("MIGRATE_TEST_SERVER は 127.0.0.1 だけです。")
BASE = TEST or "https://api.openai.com"
IMAGE = "pank-bench"
# 単価（2026-12-25、ドル）：入力、キャッシュ読み、キャッシュ書き、出力
MODELS = {"luna": ("gpt-6-luna", (0.10e-6, 0.01e-6, 0.125e-6, 0.50e-6)), "sol": ("gpt-6.2-sol", (2e-6, 0.1e-6, 2.5e-6, 10e-6))}
STAGES = {"small": ("luna", 3.0, 4), "main": ("sol", 110.0, 4)}  # モデル、予算、並列
CALLS, OUT_TOTAL, OUT_ONE = 60, 64000, 16000
ITEMS = json.loads((HERE / "items.json").read_text())
Job = collections.namedtuple("Job", "arm item version repeat")
name = lambda j: f"{j.arm}-{j.version}.{j.item}.{j.repeat}"
S, I = {"type": "string"}, {"type": "integer"}


def tool(n, d, **p):
    return {"type": "function", "name": n, "description": d, "strict": True, "parameters": {"type": "object", "properties": p, "required": list(p), "additionalProperties": False}}


TOOLS = [
    tool("read", "Read up to 400 lines of a file, starting at line `first` (1-based).", file=S, first=I, count=I),
    tool("search", "Search with a Python regular expression. `file` is a file name, or an empty string for all files.", pattern=S, file=S),
    tool("write", "Create or replace a whole file: port.nl or NOTES.md.", file=S, text=S),
    tool("replace", "Replace one exact occurrence of `old` with `new` in the C file, port.nl or NOTES.md.", file=S, old=S, new=S),
    tool("check", "Compile, build and run the existing tests."),
]


class Stop(Exception):
    pass


class Work:
    """1回ぶんの作業場所と、モデルが使える道具"""
    def __init__(s, j, d):
        s.j, s.d, s.file, s.checks = j, d, ITEMS[j.item]["show_as"], []
        if not d.exists():
            tmp = d.with_suffix(".new")
            shutil.rmtree(tmp, ignore_errors=True)
            tmp.mkdir(parents=True)
            s.box(tmp, "show", j.item, j.version, "/w")
            if j.arm == "pank":
                shutil.copy(HERE / "compiler/docs/reference/NewLang_v0_spec.md", tmp / "SPEC.md")
                shutil.copy(HERE / "compiler/tests/p2514/library.nl", tmp / "examples.nl")
            tmp.rename(d)

    def box(s, d, *a):
        p = subprocess.run(["docker", "run", "--rm", "--network", "none", "--cap-add", "NET_ADMIN", "--memory", "6g", "--pids-limit", "2000", "-v", f"{d.resolve()}:/w", IMAGE,
                            "python3", "/bench/sandbox.py", *a], stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=1200)
        if p.returncode not in (0, 1) or (a[0] != "check" and a[0] != "grade" and p.returncode):
            raise Stop(f"隔離した場所が動きません：{p.stderr.decode(errors='replace')[-400:]}")
        return p.returncode == 0, p.stdout.decode(errors="replace")

    def path(s, f, write=False):
        ok = {s.file, "NOTES.md"} | ({"port.nl"} if s.j.arm == "pank" else set())
        p = s.d / f
        if write and f not in ok:
            return None
        return p if p.resolve().is_relative_to(s.d.resolve()) and (write or p.is_file()) else None

    def use(s, n, a):
        if n == "check":
            ok, text = s.box(s.d, "check", s.j.item, "/w", *(["--c"] if s.j.arm == "c" else []))
            s.checks.append({"ok": ok, "refused": "PANK COMPILER: refused" in text, "text": text[:6000]})
            return text[-9000:]
        if n == "search":
            try:
                r = re.compile(a["pattern"])
            except re.error as e:
                return f"bad pattern: {e}"
            fs = [s.path(a["file"])] if a["file"] else sorted(p for p in s.d.rglob("*") if p.suffix in (".c", ".h", ".md", ".nl"))
            if None in fs:
                return "no such file"
            hit = [f"{p.relative_to(s.d)}:{i}: {l[:200]}" for p in fs for i, l in enumerate(p.read_text(errors="replace").splitlines(), 1) if r.search(l)]
            return "\n".join(hit[:80]) + (f"\n... {len(hit) - 80} more" if len(hit) > 80 else "") or "no match"
        p = s.path(a["file"], n in ("write", "replace"))
        if not p:
            return "no such file" if n == "read" else "that file cannot be changed"
        if n == "read":
            l = p.read_text(errors="replace").splitlines()
            k = max(1, a["first"])
            return "\n".join(f"{i}\t{x}" for i, x in enumerate(l[k - 1:k - 1 + min(400, max(1, a["count"]))], k)) + f"\n({len(l)} lines in total)"
        if n == "write":
            if a["file"] == s.file:
                return "use replace for the C file"
            p.write_text(a["text"])
            return "written"
        t = p.read_bytes().decode("utf-8", "surrogateescape") if p.exists() else ""
        if t.count(a["old"]) != 1:
            return f"`old` occurs {t.count(a['old'])} times; it must occur exactly once"
        p.write_bytes(t.replace(a["old"], a["new"]).encode("utf-8", "surrogateescape"))
        return "replaced"


class Purse:
    def __init__(s, model, cap):
        s.id, s.price = MODELS[model]
        s.cap, s.used, s.held, s.lock = cap, 0.0, 0.0, threading.Lock()

    def cost(s, u):
        d, i = u.get("input_tokens_details") or {}, u.get("input_tokens", 0)
        r, w = d.get("cached_tokens", 0), d.get("cache_write_tokens", 0)
        return (i - r - w) * s.price[0] + r * s.price[1] + w * s.price[2] + u.get("output_tokens", 0) * s.price[3]


def post(body, purse, halt):
    data = json.dumps(body, ensure_ascii=False).encode("utf-8", "replace")
    worst = len(data) / 2.5 * purse.price[2] + body["max_output_tokens"] * purse.price[3]
    for n in range(8):
        if halt.is_set():
            raise Stop("")
        with purse.lock:
            if purse.used + purse.held + worst > purse.cap:
                raise Stop("予算の上限に近づいたので止めました")
            purse.held += worst
        paid = 0.0
        try:
            q = urllib.request.Request(BASE + "/v1/responses", data, {"authorization": "Bearer " + KEY, "content-type": "application/json"}, method="POST")
            with urllib.request.build_opener(NoRedirect).open(q, timeout=1200) as r:
                m = json.loads(r.read())
            paid = purse.cost(m.get("usage") or {})
            return m, paid
        except urllib.error.HTTPError as e:
            text = e.read().decode(errors="replace").replace(KEY, "（鍵）")[:400]
            if "insufficient_quota" in text or e.code not in (408, 429, 500, 502, 503, 504):
                raise Stop(f"{e.code} {text}") from None
        except (OSError, http.client.HTTPException, ValueError):
            paid = worst  # 返事を受け取れなかった分は、最大額を使ったものとして数える
        finally:
            with purse.lock:
                purse.held -= worst
                purse.used += paid
        halt.wait(0.01 if TEST else min(60, 4 * 2 ** n) * (0.5 + random.random()))
    raise Stop("通信が続けて失敗しました")


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a):
        return None


def migrate(j, w, purse, halt):
    ask = (HERE / "prompts" / f"{j.arm}.txt").read_text().format(func=dict_swap(j), file=w.file, calls=CALLS)
    talk, log, spent, out, used, end = [{"role": "user", "content": ask}], [], 0.0, 0, 0, "上限"
    while used < CALLS and out < OUT_TOTAL:
        m, c = post({"model": purse.id, "reasoning": {"effort": "medium"}, "max_output_tokens": min(OUT_ONE, OUT_TOTAL - out), "store": False,
                     "include": ["reasoning.encrypted_content"], "tools": TOOLS, "input": talk}, purse, halt)
        if m.get("model") != purse.id and not str(m.get("model")).startswith(purse.id + "-20"):
            raise Stop(f"別のモデルが答えた：{m.get('model')}")
        spent, out = spent + c, out + (m.get("usage") or {}).get("output_tokens", 0)
        items = m.get("output", [])
        if any(x.get("type") == "refusal" for o in items if o["type"] == "message" for x in o["content"]):
            raise Stop("モデルが断りました。全部を止めます。続けずに知らせてください。")
        talk += items
        log.append({"usage": m.get("usage"), "status": m.get("status"), "output": [o for o in items if o["type"] != "reasoning"]})
        asked = [o for o in items if o["type"] == "function_call"]
        if m.get("status") == "incomplete" and not asked:
            talk.append({"role": "user", "content": "Your last reply was cut off. Continue."})
            used += 1
            continue
        if not asked:
            end = "終わり"
            break
        for o in asked:
            used += 1
            try:
                r = w.use(o["name"], json.loads(o["arguments"])) if used <= CALLS else "no tool calls left"
            except (KeyError, TypeError, ValueError) as e:
                r = f"bad arguments: {type(e).__name__}"
            talk.append({"type": "function_call_output", "call_id": o["call_id"], "output": r + f"\n[{max(0, CALLS - used)} tool calls left]"})
            log[-1].setdefault("results", []).append(r[:3000])
    ok, _ = w.box(w.d, "check", j.item, "/w", *(["--c"] if j.arm == "c" else []))
    g = json.loads(w.box(w.d, "grade", j.item, "/w")[1]) if ok else None
    port = (w.d / "port.nl").read_text(errors="replace") if (w.d / "port.nl").exists() else ""
    called = [f for f in re.findall(r"export\s*\(\s*c\s*\)\s*fn\s+(\w+)", port) if re.search(rf"\b{f}\s*\(", (w.d / w.file).read_text(errors="replace"))]
    return {"end": end, "calls": used, "out": out, "cost": spent, "existing": ok, "hidden": g, "checks": w.checks, "called": called,
            "portable": bool(ok and (j.arm == "c" or called)), "log": log} | j._asdict()


def dict_swap(j):
    t = ITEMS[j.item]["func"]
    for a, b in ITEMS[j.item]["names"]:
        t = t.replace(a, b)
    return t


def plan(stage):
    mem = [k for k, v in ITEMS.items() if v["group"] == "memory"]
    if stage == "small":
        return [Job("pank", i, "bug", 1) for i in mem]
    out = []
    for k in (1, 2):  # 1周目だけで全部の組がそろう順
        now = [Job(a, i, v, k) for i in ITEMS for a, v, n in (("pank", "bug", 2), ("c", "bug", 2), ("pank", "fixed", 1)) if k <= n]
        random.Random(f"2518 {k}").shuffle(now)
        out += now
    return out


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("stage", nargs="?", choices=STAGES)
    a.add_argument("--check", action="store_true")
    a.add_argument("--go", action="store_true", help="small の結果にかかわらず main を始める")
    a.add_argument("--out", type=pathlib.Path, default=pathlib.Path.home() / "pank-migrate")
    a = a.parse_args()
    if a.check or not a.stage:
        for s, (m, cap, _) in STAGES.items():
            print(f"{s}：{MODELS[m][0]} {len(plan(s))}回、予算 ${cap:.0f} で自動で止まる")
        print("鍵：", "あり" if KEY else "まだ", "\n何も送っていません。")
        return
    if not KEY:
        sys.exit("環境変数 PANK_PILOT_OPENAI_KEY に鍵がありません。")
    done = lambda s: [json.loads(p.read_text()) for p in sorted((a.out / s).glob("*.json"))]
    if a.stage == "main" and not a.go:
        r = done("small")
        if len(r) < len(plan("small")):
            sys.exit("先に small を最後まで走らせてください。")
        n = sum(not x["portable"] for x in r)
        if n * 2 > len(r):
            sys.exit(f"small で {n}／{len(r)}件が移植不能でした。main は判定に使えない見込みなので、始めません。")
    model, cap, width = STAGES[a.stage]
    purse, halt, why, lock = Purse(model, cap), threading.Event(), [], threading.Lock()
    runs = a.out / a.stage
    runs.mkdir(parents=True, exist_ok=True)
    purse.used = sum(r["cost"] for r in done(a.stage))
    jobs = plan(a.stage)
    todo = collections.deque(j for j in jobs if not (runs / f"{name(j)}.json").exists())
    print(f"{a.stage}：残り {len(todo)}／{len(jobs)}回", flush=True)

    def work():
        while not halt.is_set():
            with lock:
                if not todo:
                    return
                j = todo.popleft()
            try:
                d = runs / name(j)
                shutil.rmtree(d, ignore_errors=True)  # 途中で止めた回は、最初からやり直す
                r = migrate(j, Work(j, d), purse, halt)
                p = runs / f"{name(j)}.json"
                p.with_suffix(".tmp").write_text(json.dumps(r, ensure_ascii=False, indent=1))
                p.with_suffix(".tmp").replace(p)
                print(f"  {name(j)}　既存 {'通る' if r['existing'] else '落ちる'}　道具 {r['calls']}回　合計 ${purse.used:.2f}", flush=True)
            except Stop as e:
                if str(e):
                    why.append(str(e))
                halt.set()
            except Exception as e:
                why.append(f"思わぬ失敗：{name(j)} {type(e).__name__} {e}".replace(KEY, "（鍵）"))
                halt.set()

    ts = [threading.Thread(target=work, daemon=True) for _ in range(width)]
    try:
        for t in ts:
            t.start()
        for t in ts:
            while t.is_alive():
                t.join(0.5)
    except KeyboardInterrupt:
        halt.set()
        why.append("止めました。続きは同じコマンドで")
    to = a.out.with_suffix(".tar.gz")
    with tarfile.open(to, "w:gz") as t:
        for p in sorted(a.out.rglob("*")):
            if p.is_file() and "include" not in p.parts and p.name != "SPEC.md":
                t.add(p, p.relative_to(a.out))
    r = done(a.stage)
    print(f"\n{len(r)}／{len(jobs)}回　移植できた {sum(x['portable'] for x in r)}　${purse.used:.2f}\n渡すファイル：{to}")
    if why:
        sys.exit(f"止まりました。{why[0]}")


if __name__ == "__main__":
    main()
