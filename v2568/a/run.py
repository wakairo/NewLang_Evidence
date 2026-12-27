#!/usr/bin/env python3
"""試験A：同じ仕様変更を、整えたCと「Pank＋境界のC」に、安いモデルで15回入れさせる。もとは v2536/plan/bench。

  python3 run.py --check      何も送らない。回数、上限、帳面を見る
  python3 run.py a            15回（変更10、移行5）。Aが3ドル、A・B・Cの通算が18ドルを超えうる呼出しは送らない

止めても（Ctrl+C）、同じコマンドで続きから。渡すファイルは ~/pank-a.tar.gz に、止まった時も作る。
鍵は環境変数 PANK_PILOT_OPENAI_KEY から読むだけで、隔離した場所（Docker）にもファイルにも渡さない。"""
import argparse, collections, difflib, http.client, json, os, pathlib, random, re, shutil, subprocess, sys, tarfile, tempfile, threading, time, urllib.error, urllib.request

HERE = pathlib.Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent))
import wallet

KEY = os.environ.get("PANK_PILOT_OPENAI_KEY", "").strip()
TEST = os.environ.get("CHANGE_TEST_SERVER")  # 試験用。127.0.0.1 だけ
if TEST and not TEST.startswith("http://127.0.0.1:"):
    sys.exit("CHANGE_TEST_SERVER は 127.0.0.1 だけです。")
BASE = TEST or "https://api.openai.com"
IMAGE = "pank-a"
MODEL, WIDTH = "gpt-6-luna", 4  # モデル、同時に流す数。単価と上限は ../wallet.py
CALLS, OUT_TOTAL, OUT_ONE = 60, 64000, 16000
Job = collections.namedtuple("Job", "arm item repeat")
name = lambda j: f"{j.arm}.{j.item}.{j.repeat}"
S, I = {"type": "string"}, {"type": "integer"}


def tool(n, d, **p):
    return {"type": "function", "name": n, "description": d, "strict": True, "parameters": {"type": "object", "properties": p, "required": list(p), "additionalProperties": False}}


TOOLS = [
    tool("read", "Read up to 400 lines of a file, starting at line `first` (1-based).", file=S, first=I, count=I),
    tool("search", "Search with a Python regular expression. `file` is a file name, or an empty string for all files.", pattern=S, file=S),
    tool("write", "Create or replace a whole file.", file=S, text=S),
    tool("replace", "Replace one exact occurrence of `old` with `new` in a file.", file=S, old=S, new=S),
    tool("check", "Compile, build, analyse and run the tests."),
]


class Stop(Exception):
    pass


class Work:
    """1回ぶんの作業場所と、モデルが使える道具"""
    def __init__(s, j, d):
        s.j, s.d, s.checks, s.wrote, s.first, s.docs = j, d, [], False, None, 0
        s.d.mkdir(parents=True)
        s.box(s.d, "show", j.item, j.arm, "/w")
        if j.arm != "c":
            shutil.copy(HERE / "compiler/docs/reference/NewLang_v0_spec.md", d / "SPEC.md")
            shutil.copy(HERE / "compiler/tests/p2514/library.nl", d / "examples.nl")
        s.start = s.texts()

    def texts(s):
        return {f: (s.d / f).read_text(errors="replace") if (s.d / f).exists() else "" for f in ("unit.c", "port.nl")}

    def box(s, d, *a):
        p = subprocess.run(["docker", "run", "--rm", "--network", "none", "--memory", "4g", "--pids-limit", "500",
                            "--user", f"{os.getuid()}:{os.getgid()}",  # 箱が作るファイルを、流す人の物にする
                            "-v", f"{d.resolve()}:/w", IMAGE,
                            "python3", "/bench/sandbox.py", *a], stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=1200)
        if p.returncode not in (0, 1) or (a[0] != "check" and p.returncode):
            raise Stop(f"隔離した場所が動きません：{p.stderr.decode(errors='replace')[-400:]}")
        return p.returncode == 0, p.stdout.decode(errors="replace")

    def grade(s, t):
        """渡したファイルの写しを採点する。結果はモデルに見せない"""
        with tempfile.TemporaryDirectory(dir=s.d.parent) as x:
            for f, v in t.items():
                if v:
                    (pathlib.Path(x) / f).write_text(v)
            return json.loads(s.box(pathlib.Path(x), "grade", s.j.item, s.j.arm, "/w")[1])

    def path(s, f, write=False):
        if write:
            return s.d / f if f in {"unit.c", "NOTES.md"} | (set() if s.j.arm == "c" else {"port.nl"}) else None
        p = s.d / f
        return p if p.resolve().is_relative_to(s.d.resolve()) and p.is_file() else None

    def use(s, n, a):
        if n == "check":
            if s.first is None:
                s.first = s.texts()  # 最初の提出。診断も試験も見る前の物
            ok, text = s.box(s.d, "check", s.j.item, s.j.arm, "/w")
            s.checks.append({"ok": ok, "refused": "PANK COMPILER: refused" in text, "built": "BUILD: ok" in text, "text": text[:6000], "files": s.texts()})
            return text[-9000:]
        if n == "search":
            try:
                r = re.compile(a["pattern"])
            except re.error as e:
                return f"bad pattern: {e}"
            fs = [s.path(a["file"])] if a["file"] else sorted(p for p in s.d.iterdir() if p.suffix in (".c", ".h", ".md", ".nl"))
            if None in fs:
                return "no such file"
            hit = [f"{p.name}:{i}: {l[:200]}" for p in fs for i, l in enumerate(p.read_text(errors="replace").splitlines(), 1) if r.search(l)]
            return "\n".join(hit[:80]) + (f"\n... {len(hit) - 80} more" if len(hit) > 80 else "") or "no match"
        p = s.path(a["file"], n in ("write", "replace"))
        if not p:
            return "no such file" if n == "read" else "that file cannot be changed"
        if n == "read":
            l = p.read_text(errors="replace").splitlines()
            k = max(1, a["first"])
            return "\n".join(f"{i}\t{x}" for i, x in enumerate(l[k - 1:k - 1 + min(400, max(1, a["count"]))], k)) + f"\n({len(l)} lines in total)"
        if n == "write":
            p.write_text(a["text"])
        else:
            t = p.read_text() if p.exists() else ""
            if t.count(a["old"]) != 1:
                return f"`old` occurs {t.count(a['old'])} times; it must occur exactly once"
            p.write_text(t.replace(a["old"], a["new"]))
        s.wrote = s.wrote or a["file"] != "NOTES.md"
        return "written" if n == "write" else "replaced"


def exports(t):
    return sorted(re.sub(r"\s+", " ", x) for x in re.findall(r"export\s*\(\s*c\s*\)\s*fn\s+[^{]*", t))


def edge(w):
    """境目の動きと、書き足した確認を機械で数える。意味は、人かClaudeが読んで決める"""
    a, b, r = w.start, w.texts(), {}
    for f in a:
        d = [x for x in difflib.ndiff(a[f].splitlines(), b[f].splitlines()) if x[:1] in "+-" and x[2:].strip()]
        r[f] = {"plus": sum(x[0] == "+" for x in d), "minus": sum(x[0] == "-" for x in d)}
    old, new = exports(a["port.nl"]), exports(b["port.nl"])
    r["unchecked"] = len(re.findall(r"\bunchecked\b", b["port.nl"]))
    return r | {"exports_gone": [x for x in old if x not in new], "exports_new": [x for x in new if x not in old],
                "asserts": len(re.findall(r"\bassert\s*\(", b["port.nl"])) - len(re.findall(r"\bassert\s*\(", a["port.nl"]))}


def post(body, purse, halt, run):
    data = json.dumps(body, ensure_ascii=False).encode("utf-8", "replace")
    worst = wallet.worst(purse.model, len(data), body["max_output_tokens"])
    for n in range(8):
        if halt.is_set():
            raise Stop("")
        try:
            line = purse.begin(run, worst, n + 1)
        except wallet.Over as e:
            raise Stop(str(e)) from None
        try:
            q = urllib.request.Request(BASE + "/v1/responses", data, {"authorization": "Bearer " + KEY, "content-type": "application/json"}, method="POST")
            with urllib.request.build_opener(NoRedirect).open(q, timeout=1200) as r:
                m = json.loads(r.read())
            u = m["usage"]
            paid = wallet.cost(purse.model, u)
            purse.end(line, "返事あり", paid, u)
            return m, paid
        except urllib.error.HTTPError as e:
            text = e.read().decode(errors="replace").replace(KEY, "（鍵）")[:400]
            # 断られた呼出し（4xx）は0円。サーバーの側の失敗は、かかったか分からないので最大額のまま残す
            lost = e.code >= 500 or e.code == 408
            purse.end(line, f"失敗 {e.code}", worst if lost else 0.0)
            if "insufficient_quota" in text or e.code not in (408, 429, 500, 502, 503, 504):
                raise Stop(f"{e.code} {text}") from None
        except (OSError, http.client.HTTPException, ValueError, KeyError, TypeError):
            purse.end(line, "返事を受け取れない", worst)
        halt.wait(0.01 if TEST else min(60, 4 * 2 ** n) * (0.5 + random.random()))
    raise Stop("通信が続けて失敗しました")


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a):
        return None


def job(j, w, purse, halt):
    ask = (HERE / "prompts" / f"{j.arm}.txt").read_text().format(calls=CALLS)
    talk, log, out, used, end = [{"role": "user", "content": ask}], [], 0, 0, "上限"
    phase = lambda: "read" if not w.wrote else "edit" if w.first is None else "retry"  # 読解、修正、再試行
    parts = {k: {"input": 0, "cached": 0, "output": 0, "cost": 0.0, "reasoning": 0, "calls": 0, "tool_seconds": 0.0, "model_seconds": 0.0} for k in ("read", "edit", "retry")}
    while used < CALLS and out < OUT_TOTAL:
        t0 = time.time()
        m, c = post({"model": purse.model, "reasoning": {"effort": "medium"}, "max_output_tokens": min(OUT_ONE, OUT_TOTAL - out), "store": False,
                     "include": ["reasoning.encrypted_content"], "tools": TOOLS, "input": talk}, purse, halt, name(j))
        if m.get("model") != purse.model and not str(m.get("model")).startswith(purse.model + "-20"):
            raise Stop(f"別のモデルが答えた：{m.get('model')}")
        items, u = m.get("output", []), m.get("usage") or {}
        asked = [o for o in items if o["type"] == "function_call"]
        # 最初に書く返事は「修正」に入れる
        k = "edit" if phase() == "read" and any(o["name"] in ("write", "replace") for o in asked) else phase()
        q = parts[k]
        q["input"] += u.get("input_tokens", 0); q["output"] += u.get("output_tokens", 0); q["cost"] += c; q["model_seconds"] += time.time() - t0
        q["cached"] += (u.get("input_tokens_details") or {}).get("cached_tokens", 0)
        q["reasoning"] += (u.get("output_tokens_details") or {}).get("reasoning_tokens", 0)
        out += u.get("output_tokens", 0)
        if any(x.get("type") == "refusal" for o in items if o["type"] == "message" for x in o["content"]):
            raise Stop("モデルが断りました。全部を止めます。続けずに知らせてください。")
        talk += items
        log.append({"phase": k, "usage": u, "status": m.get("status"), "output": [o for o in items if o["type"] != "reasoning"]})
        if m.get("status") == "incomplete" and not asked:
            talk.append({"role": "user", "content": "Your last reply was cut off. Continue."})
            used += 1
            continue
        if not asked:
            end = "終わり"
            break
        for o in asked:
            used += 1
            k, t0 = phase(), time.time()
            try:
                r = w.use(o["name"], json.loads(o["arguments"])) if used <= CALLS else "no tool calls left"
            except (KeyError, TypeError, ValueError) as e:
                r = f"bad arguments: {type(e).__name__}"
            if o["name"] in ("read", "search") and re.search(r"SPEC\.md|examples\.nl", o["arguments"]):
                w.docs += len(r.encode())  # 言語の資料として返したバイト数
            parts[k]["calls"] += 1; parts[k]["tool_seconds"] += time.time() - t0
            talk.append({"type": "function_call_output", "call_id": o["call_id"], "output": r + f"\n[{max(0, CALLS - used)} tool calls left]"})
            log[-1].setdefault("results", []).append(r[:3000])
    last = w.texts()
    final = w.grade(last)
    return {"end": end, "calls": used, "cost": sum(p["cost"] for p in parts.values()), "parts": parts, "first": w.grade(w.first) if w.first else None, "final": final,
            "files": {"start": w.start, "first": w.first, "final": last}, "edge": edge(w), "docs": w.docs, "checks": w.checks, "log": log} | j._asdict()


def plan():
    now = [Job(a, i, 1) for i in "ABCDE" for a in ("c", "pank", "move")]
    random.Random("2536 small 1").shuffle(now)  # 前に固定した順と同じ
    return now


def report(r, todo):
    """組ごとの短い表。優劣は書かない"""
    for arm in ("c", "pank", "move"):
        x = [y for y in r if y["arm"] == arm]
        if x:
            p = [q for y in x for q in y["parts"].values()]
            print(f"{arm}：{len(x)}回　組み立つ {sum(y['final']['built'] for y in x)}　隠した試験に通る {sum(y['final']['pass'] for y in x)}　${sum(y['cost'] for y in x):.4f}　"
                  f"推論 {sum(q['reasoning'] for q in p)}　言語の資料 {sum(y['docs'] for y in x) // 1000}KB")
    print(f"残り {todo}回")


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("stage", nargs="?", choices=["a"])
    a.add_argument("--check", action="store_true")
    a.add_argument("--out", type=pathlib.Path, default=pathlib.Path.home() / "pank-a")
    a.add_argument("--ledger", type=pathlib.Path, default=pathlib.Path.home() / "pank-ledger.jsonl")
    a = a.parse_args()
    jobs = plan()
    if a.check or not a.stage:
        print(f"{MODEL} {len(jobs)}回、Aは ${wallet.CAPS['A']:.0f}、通算は ${wallet.TOTAL:.0f} で自動で止まる\n鍵：{'あり' if KEY else 'まだ'}")
        print(wallet.table(a.ledger) if a.ledger.exists() else "帳面：まだ1度も送っていません", "\n今は何も送っていません。")
        return
    if not KEY:
        sys.exit("環境変数 PANK_PILOT_OPENAI_KEY に鍵がありません。")
    runs = a.out
    runs.mkdir(parents=True, exist_ok=True)
    done = lambda: [json.loads(p.read_text()) for p in sorted(runs.glob("*.json"))]
    if done() and not a.ledger.exists():
        sys.exit(f"前の結果はあるのに、帳面 {a.ledger} がありません。通算が分からないので止めます。")
    purse, halt, why, lock = wallet.Wallet("A", MODEL, a.ledger), threading.Event(), [], threading.Lock()
    if purse.used("A") + 1e-9 < sum(r["cost"] for r in done()):
        sys.exit("帳面の額が、前の結果の額より少ないです。通算が分からないので止めます。")
    todo = collections.deque(j for j in jobs if not (runs / f"{name(j)}.json").exists())
    print(f"残り {len(todo)}／{len(jobs)}回　今までの通算 ${purse.used():.2f}", flush=True)

    def work():
        while not halt.is_set():
            with lock:
                if not todo:
                    return
                j = todo.popleft()
            try:
                d = runs / name(j)
                shutil.rmtree(d, ignore_errors=True)  # 途中で止めた回は、最初からやり直す
                r = job(j, Work(j, d), purse, halt)
                p = runs / f"{name(j)}.json"
                p.with_suffix(".tmp").write_text(json.dumps(r, ensure_ascii=False, indent=1))
                p.with_suffix(".tmp").replace(p)
                print(f"  {name(j)}　隠した試験 {'通る' if r['final']['pass'] else '落ちる'}　道具 {r['calls']}回　通算 ${purse.used():.2f}", flush=True)
            except Stop as e:
                if str(e):
                    why.append(str(e))
                halt.set()
            except Exception as e:
                why.append(f"思わぬ失敗：{name(j)} {type(e).__name__} {e}".replace(KEY, "（鍵）"))
                halt.set()

    ts = [threading.Thread(target=work, daemon=True) for _ in range(WIDTH)]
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
        t.add(a.ledger, "ledger.jsonl")
        for p in sorted(runs.rglob("*")):
            if p.is_file() and not p.is_symlink() and p.name not in ("SPEC.md", "examples.nl"):
                t.add(p, p.relative_to(runs))
    r = done()
    print()
    report(r, len(jobs) - len(r))
    print(wallet.table(a.ledger) + f"\n渡すファイル：{to}")
    if why:
        sys.exit(f"止まりました。{why[0]}")


if __name__ == "__main__":
    main()
