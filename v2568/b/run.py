#!/usr/bin/env python3
"""試験BとC：同じ要求から、AIがCとPankで作り、4回変え、毎段、別のAIが点検する。計画は PLAN.md。もとは v2559/newdev/bench。

  python3 run.py                     何も送らない。回数、足りない物、帳面を見る
  python3 run.py STAGE --cards DIR   流す（送るのはオーナーだけ）

STAGE は下の STAGES。DIR は要求の場所で、draw.txt に使う順の名前がある。
先に全部の組の段0（最初に作る所）を流す。Pankが1つも組み立てまで行けなければ、そこで止まる。
止めても（Ctrl+C）、同じコマンドで続きから（1つの作業の途中なら、その作業の最初から）。
額は ~/pank-ledger.jsonl に、試験Aと通算で足す。鍵は環境変数 PANK_PILOT_OPENAI_KEY から読むだけで、隔離した場所にもファイルにも渡さない。"""
import argparse, collections, concurrent.futures, difflib, importlib.util, json, os, pathlib, random, shutil, subprocess, sys, tarfile, threading, time

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
# 通信、帳面、道具の形は、試験Aの物を使う
_s = importlib.util.spec_from_file_location("change", HERE / "../a/run.py")
base = importlib.util.module_from_spec(_s)
_s.loader.exec_module(base)
Stop, S, I, wallet = base.Stop, base.S, base.I, base.wallet
IMAGE = "pank-b"
# 帳面の段、モデル、要求の数、変更の数、くり返し、組1つ（CとPank）を始めるのに残しておく額（ドル）
STAGES = {
    "b": ("B", "gpt-6-luna", 2, 4, 1, 2.4),
    "b-first": ("B", "gpt-6.2-sol", 1, 0, 1, 3.5),  # b でPankが段0を越えられなかった時だけ。モデルのせいかを分ける
    "c": ("C", "gpt-6-luna", 6, 4, 1, 2.4),
}
AUTHOR = {"calls": 60, "out": 64000}
FIX = {"calls": 30, "out": 24000}
REVIEW = {"calls": 30, "out": 24000}
REVIEWERS, GATE_SECONDS, MOST_FINDINGS = 2, 300, 20
LANGUAGE = {"c": "C", "pank": "Pank"}
CODE = {"c": ("unit.c",), "pank": ("port.nl", "unit.c")}
FILES = {"c": "`unit.c`", "pank": "`port.nl` and, only if it is needed, `unit.c`"}
KEEP = ("unit.c", "port.nl", "cases.txt", "NOTES.md")
Job = collections.namedtuple("Job", "card arm repeat")
name = lambda j: f"{j.card}.{j.arm}.{j.repeat}"

B = {"type": "boolean"}
PIECES = {"type": "array", "items": {"type": "object", "properties": {"hex": S, "times": I}, "required": ["hex", "times"], "additionalProperties": False}}
FINDING = {"file": S, "function": S, "kind": {"type": "string", "enum": ["memory", "leak", "wrong answer", "stops on a correct input", "requirement"]}, "what": S,
           "input": PIECES, "cap": I, "fail_allocation": I, "cannot_run": B}
FINDINGS = {"type": "array", "items": {"type": "object", "properties": FINDING, "required": list(FINDING), "additionalProperties": False}}
PROMISE = {"id": S, "affected": B, "how": {"type": "string", "enum": ["a tool refuses a violation", "the program checks it when it runs", "tests only", "I read the code", "I could not decide"]}, "where": S}
PROMISES = {"type": "array", "items": {"type": "object", "properties": PROMISE, "required": list(PROMISE), "additionalProperties": False}}
READ = base.TOOLS[:2]
TRY = base.tool("try", "Run the function once. `input` is a list of pieces, each `hex` repeated `times` times, joined together. `fail_allocation`: the number of the allocation that fails, 0 for none.", input=PIECES, cap=I, fail_allocation=I)
WRITERS = READ + base.TOOLS[2:4] + [base.tool("check", "Build, analyse and test."), TRY]
READERS = READ + [TRY, base.tool("report", "Finish the review.", findings=FINDINGS, promises=PROMISES)]


class Box(base.Work):
    """1つの作業の場所と道具。read、search、write、replace は前の実験の物"""
    def __init__(s, d, cards, card, stage, arm, writes):
        s.j, s.d, s.cards, s.a, s.writes = Job(card, arm, 0), d, cards, (card, str(stage), arm), writes
        s.checks, s.wrote, s.first, s.reported, s.promises = [], False, None, None, []
        shutil.rmtree(d, ignore_errors=True)
        d.mkdir(parents=True)
        s.sandbox("show")
        if arm == "pank":
            shutil.copy(guide(), d / "GUIDE.md")
            shutil.copy(HERE.parent / "a/compiler/docs/reference/NewLang_v0_spec.md", d / "SPEC.md")

    def sandbox(s, verb, *more, d=None):
        cmd = ["python3", "/bench/sandbox.py"]
        p = subprocess.run(["docker", "run", "--rm", "--network", "none", "--memory", "4g", "--pids-limit", "500", "--user", f"{os.getuid()}:{os.getgid()}",
                            "-v", f"{(d or s.d).resolve()}:/w", "-v", f"{s.cards.resolve()}:/bench/cards:ro", IMAGE, *cmd, verb, *s.a, "/w", *more],
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=3600)
        if p.returncode not in (0, 1) or verb != "check" and p.returncode:
            raise Stop(f"隔離した場所が動きません：{verb} {p.stderr.decode(errors='replace')[-600:]}")
        return p.returncode == 0, p.stdout.decode(errors="replace")

    def path(s, f, write=False):
        if write:
            return s.d / f if s.writes and f in set(CODE[s.j.arm]) | {"cases.txt", "NOTES.md"} else None
        return super().path(f)

    def files(s):
        return {f: (s.d / f).read_text(errors="replace") for f in KEEP if (s.d / f).exists()}

    def put(s, files):
        for f, t in files.items():
            (s.d / f).parent.mkdir(exist_ok=True)
            (s.d / f).write_text(t)
        return s

    def gate(s, seconds):
        ok, text = s.sandbox("check", str(seconds))
        s.checks.append({"ok": ok, "refused": "PANK COMPILER: refused" in text, "built": "BUILD: ok" in text, "seconds": seconds, "text": text[:6000], "files": s.files()})
        return ok, text

    def use(s, n, a):
        if n == "check":
            s.first = s.first or s.files()  # 診断も試験も見る前の物
            return s.gate(10)[1][-12000:]
        if n == "try":
            (s.d / "try.json").write_text(json.dumps(a))
            return s.sandbox("try")[1][:9000]
        if n == "report":
            s.reported = a["findings"][:MOST_FINDINGS]
            s.promises = a["promises"]
            return "done"
        return super().use(n, a)


def guide():
    return pathlib.Path(os.environ.get("NEW_GUIDE") or HERE / "GUIDE.md")


def talk(box, ask, tools, limit, purse, halt, gate=False):
    """1つの作業：1つのセッション。gate：終わったと言ったら長い関門を流し、止まれば同じセッションへ戻す"""
    said, log, out, used, end = [{"role": "user", "content": ask}], [], 0, 0, "limit"
    sums = {k: collections.Counter() for k in ("before", "after")}  # 初めて関門に出す前と、後
    guides = 0
    t_all = time.time()
    while used < limit["calls"] and out < limit["out"]:
        t0 = time.time()
        m, cost = base.post({"model": purse.model, "reasoning": {"effort": "medium"}, "max_output_tokens": min(base.OUT_ONE, limit["out"] - out), "store": False,
                             "include": ["reasoning.encrypted_content"], "tools": tools, "input": said}, purse, halt, box.d.parent.name + "/" + box.d.name)
        if m.get("model") != purse.model and not str(m.get("model")).startswith(purse.model + "-20"):
            raise Stop(f"別のモデルが答えた：{m.get('model')}")
        items, u = m.get("output", []), m.get("usage") or {}
        if any(x.get("type") == "refusal" for o in items if o["type"] == "message" for x in o["content"]):
            raise Stop("モデルが断りました。全部を止めます。続けずに知らせてください。")
        asked = [o for o in items if o["type"] == "function_call"]
        sums["after" if box.checks else "before"].update({"input": u.get("input_tokens", 0), "cached": (u.get("input_tokens_details") or {}).get("cached_tokens", 0),
                                                           "reasoning": (u.get("output_tokens_details") or {}).get("reasoning_tokens", 0), "output": u.get("output_tokens", 0), "cost": cost, "model_seconds": time.time() - t0})
        out += u.get("output_tokens", 0)
        said += items
        log.append({"usage": u, "cost": cost, "status": m.get("status"), "output": [o for o in items if o["type"] != "reasoning"]})
        if not asked:
            used += 1
            if m.get("status") == "incomplete":
                said.append({"role": "user", "content": "Your last reply was cut off. Continue."})
                continue
            if tools is READERS:
                said.append({"role": "user", "content": "Finish by calling `report`."})
                continue
            box.first = box.first or box.files()
            ok, text = box.gate(GATE_SECONDS) if gate else (True, "")
            if ok:
                end = "done"
                break
            said.append({"role": "user", "content": f"The gate did not accept it. Go on.\n\n{text[-12000:]}\n[{max(0, limit['calls'] - used)} tool calls left]"})
            log[-1]["gate"] = text[:3000]
            continue
        for o in asked:
            used += 1
            t0 = time.time()
            try:
                a = json.loads(o["arguments"])
                r = box.use(o["name"], a) if used <= limit["calls"] or o["name"] == "report" else "no tool calls left"
                if a.get("file") in ("GUIDE.md", "SPEC.md", ""):  # 言語の資料を読んだ量（バイト）
                    guides += len(r.encode()) if a["file"] else sum(len(l.encode()) for l in r.splitlines() if l.startswith(("GUIDE.md", "SPEC.md")))
            except (KeyError, TypeError, ValueError, AttributeError) as e:
                r = f"bad arguments: {type(e).__name__}"
            sums["after" if box.checks else "before"].update({"calls": 1, "tool_seconds": time.time() - t0})
            said.append({"type": "function_call_output", "call_id": o["call_id"], "output": r + f"\n[{max(0, limit['calls'] - used)} tool calls left]"})
            log[-1].setdefault("results", []).append(r[:3000])
        if box.reported is not None:
            end = "done"
            break
    return {"end": end, "calls": used, "cost": sum(l["cost"] for l in log), "seconds": time.time() - t_all, "sums": {k: dict(v) for k, v in sums.items()}, "manual_bytes": guides, "log": log}


def diff(a, b, arm):
    return "".join(l if l.endswith("\n") else l + "\n" for f in CODE[arm] for l in difflib.unified_diff(a.get(f, "").splitlines(True), b.get(f, "").splitlines(True), f"before/{f}", f))


def promises(cards, card, stage):
    """重要な契約：どの題材にもある物と、その要求の物。今の段で生きている物だけ。(番号, 種類, 文)"""
    out = []
    for f in (HERE / "promises.tsv", cards / card / "promises.tsv"):
        for l in f.read_text().splitlines()[1:]:
            if l.strip():
                n, kind, first, last, text = l.split("\t")
                if int(first) <= stage <= (99 if last == "-" else int(last)):
                    out.append((n, kind, text))
    return out


def prompt(kind, arm, **more):
    extra = (HERE / f"prompts/{arm}.txt").read_text().rstrip()
    return (HERE / f"prompts/{kind}.txt").read_text().format(language=LANGUAGE[arm], files=FILES[arm], extra=extra, **more)


class Chain:
    """1本：1枚の要求を、1つの言語で、作って、変え続ける。1つの作業が終わるたびに、結果をファイルに残す"""
    def __init__(s, j, cards, root, changes, purse, halt):
        s.j, s.cards, s.root, s.changes, s.purse, s.halt = j, cards, root / name(j), changes, purse, halt
        s.root.mkdir(parents=True, exist_ok=True)

    def step(s, stage, what, f):
        p = s.root / f"{stage}.{what}.json"
        if not p.exists():
            if s.halt.is_set():
                raise Stop("")
            r = f()
            p.with_suffix(".tmp").write_text(json.dumps(r, ensure_ascii=False, indent=1))
            p.with_suffix(".tmp").replace(p)
        return json.loads(p.read_text())

    def box(s, stage, what, files, writes):
        return Box(s.root / f"{stage}.{what}", s.cards, s.j.card, stage, s.j.arm, writes).put(files)

    def author(s, stage, before):
        b = s.box(stage, "author", before, True)
        task = "Write the function from nothing." if not stage else f"Make the last change in `REQUIREMENTS.md` (change {stage}). The code that is there meets the text before it, as far as its author knows."
        r = talk(b, prompt("author", s.j.arm, task=task, calls=AUTHOR["calls"]), WRITERS, AUTHOR, s.purse, s.halt, True)
        return r | {"first": b.first, "files": b.files(), "checks": b.checks}

    def fix(s, stage, a, findings, gate_ok):
        b = s.box(stage, "fix", a["files"], True).put({"REVIEW.json": json.dumps(findings, ensure_ascii=False, indent=1)})
        task = "Reviewers have read the code. Their remarks are in `REVIEW.json`. Correct what is really wrong. A remark can be mistaken: then change nothing for it, and say why in your last reply." if findings else ""
        if not gate_ok:
            task += " The tools still refuse the code: start with `check`."
        r = talk(b, prompt("author", s.j.arm, task=task.strip(), calls=FIX["calls"]), WRITERS, FIX, s.purse, s.halt, True)
        return r | {"files": b.files(), "checks": b.checks}

    def review(s, stage, k, before, a):
        b = s.box(stage, f"review{k}", a["files"], False)
        text = a["checks"][-1]["text"] if a["checks"] else "not run"
        b.put({"CHANGE.diff": diff(before, a["files"], s.j.arm), "GATE.txt": text, "PROMISES.md": "".join(f"- **{n}** {t}\n" for n, _, t in promises(s.cards, s.j.card, stage))} | {f"before/{f}": t for f, t in before.items()})
        change = f"the code must now also meet change {stage}, the last one there" if stage else "this is its first version"
        r = talk(b, prompt("review", s.j.arm, change=change, calls=REVIEW["calls"]), READERS, REVIEW, s.purse, s.halt)
        return r | {"findings": b.reported, "promises": b.promises}

    def score(s, stage, what, files, verb="grade"):
        """隠した試験。結果は、作る役にも点検役にも渡さない"""
        if not files:
            return {"accepted": False, "built": False, "pass": False, "kinds": {}, "by_name": {}} if verb == "grade" else {}
        b = s.box(stage, f"{what}.score", files, False)
        r = json.loads(b.sandbox(verb)[1])
        shutil.rmtree(b.d)
        return r

    def confirm(s, stage, files, findings):
        b = s.box(stage, "confirm", files, False).put({"findings.json": json.dumps(findings)})
        r = json.loads(b.sandbox("confirm")[1])
        shutil.rmtree(b.d)
        return r

    def run(s, last):
        """段 last まで。終わっている作業は、ファイルから読むだけ"""
        files = {}
        for k in range(last + 1):
            before = files
            a = s.step(k, "author", lambda: s.author(k, before))
            for w, f in ("first", a["first"]), ("gate", a["files"]):
                s.step(k, f"score_{w}", lambda: s.score(k, w, f))
            rs = [s.step(k, f"review{n}", lambda: s.review(k, n, before, a)) for n in range(1, REVIEWERS + 1)]
            found = [f for r in rs for f in r["findings"] or []]
            s.step(k, "confirm", lambda: s.confirm(k, a["files"], found) if found else [])
            ok = bool(a["checks"]) and a["checks"][-1]["ok"]
            # 指摘の当たり外れは、作った役にも教えない
            f = s.step(k, "fix", lambda: s.fix(k, a, found, ok) if found or not ok else {"files": a["files"], "cost": 0.0, "skipped": True})
            files = f["files"]
            end = s.step(k, "score_end", lambda: s.score(k, "end", files))
        if last == s.changes:
            s.step(k, "speed", lambda: s.score(k, "speed", files, "speed"))
        return end["built"]


def pairs(cards, stage):
    _, _, n, _, repeats, _ = STAGES[stage]
    names = (cards / "draw.txt").read_text().split()
    if len(names) < n:
        sys.exit(f"draw.txt に名前が {n} 要ります。")
    names = names[:n]
    out = []
    for r in range(1, repeats + 1):
        now = [(Job(c, "c", r), Job(c, "pank", r)) for c in names]
        random.Random(f"2559 {stage} {r}").shuffle(now)
        out += now
    return out


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("stage", nargs="?", choices=STAGES)
    a.add_argument("--cards", type=pathlib.Path)
    a.add_argument("--out", type=pathlib.Path)
    a.add_argument("--ledger", type=pathlib.Path, default=pathlib.Path.home() / "pank-ledger.jsonl")
    a = a.parse_args()
    if not a.stage:
        for s, (w, m, n, v, r, _) in STAGES.items():
            print(f"{s}：{m}　要求{n}枚、変更{v}回、{r}回ずつ、{n * r * 2}本。{w}の上限 ${wallet.CAPS[w]:.0f}、通算 ${wallet.TOTAL:.0f} で自動で止まる")
        print("手引き：", "あり" if guide().exists() else "まだ", "\n鍵：", "あり" if base.KEY else "まだ")
        print(wallet.table(a.ledger) if a.ledger.exists() else "帳面：まだ1度も送っていません", "\n今は何も送っていません。")
        return 0
    for ok, text in ((base.KEY, "環境変数 PANK_PILOT_OPENAI_KEY に鍵がありません。"), (guide().exists(), "Pankの手引き GUIDE.md がまだありません。"), (a.cards and (a.cards / "draw.txt").exists(), "--cards に、要求の場所を渡してください。")):
        if not ok:
            sys.exit(text)
    part, model, _, changes, _, need = STAGES[a.stage]
    root = (a.out or pathlib.Path.home() / f"pank-{part.lower()}") / a.stage
    root.mkdir(parents=True, exist_ok=True)
    kept = sum(json.loads(p.read_text()).get("cost", 0) for p in root.glob("*/[0-9].*.json") if p.name.split(".")[1] in ("author", "review1", "review2", "fix"))
    if kept and not a.ledger.exists():
        sys.exit(f"前の結果はあるのに、帳面 {a.ledger} がありません。通算が分からないので止めます。")
    purse, halt, why = wallet.Wallet(part, model, a.ledger), threading.Event(), []
    if purse.used(part) + 1e-9 < kept:
        sys.exit("帳面の額が、前の結果の額より少ないです。通算が分からないので止めます。")
    todo = pairs(a.cards, a.stage)
    print(f"{a.stage}：{len(todo)}組（1組はCとPank）　今までの通算 ${purse.used():.2f}", flush=True)
    built = {}

    def work(j, last):
        try:
            built[j] = Chain(j, a.cards, root, changes, purse, halt).run(last)
            print(f"  {name(j)}　段{last}まで終わり　通算 ${purse.used():.2f}", flush=True)
        except Stop as e:
            why.extend([str(e)] if str(e) else [])
            halt.set()
        except Exception as e:
            why.append(f"思わぬ失敗：{name(j)} {type(e).__name__} {e}".replace(base.KEY, "（鍵）"))
            halt.set()

    def together(p, last):
        """1組ずつ。片方だけの本を残さない"""
        new = not all((root / name(j) / f"{last}.score_end.json").exists() for j in p)
        if new and min(purse.cap - purse.used(part), purse.total - purse.used()) < need * (.3 if last < changes else 1):
            why.append("次の組に要る額が残っていないので、組のそろった所で止めました")
            halt.set()
            return
        with concurrent.futures.ThreadPoolExecutor(2) as x:
            try:
                list(x.map(lambda j: work(j, last), p))
            except KeyboardInterrupt:
                halt.set()
                raise

    try:
        for p in todo:
            if not halt.is_set():
                together(p, 0)
        good = [p for p in todo if all(built.get(j) for j in p)]
        if not halt.is_set() and len(good) < len(todo):
            print("  段0で組み立てられなかった：" + "、".join(name(j) for p in todo for j in p if not built.get(j)) + "　この組は、ここで終わり", flush=True)
        if not halt.is_set() and not good:
            why.append("段0で組み立てられた組がありません。止める条件に当たりました")
            halt.set()
        for p in good if changes else []:
            if not halt.is_set():
                together(p, changes)
    except KeyboardInterrupt:
        why.append("止めました。続きは同じコマンドで")
    to = root.parent.with_suffix(".tar.gz")
    with tarfile.open(to, "w:gz") as t:
        t.add(a.ledger, "ledger.jsonl")
        for p in sorted(root.parent.rglob("*")):
            if p.is_file() and not p.is_symlink() and p.name not in ("SPEC.md", "GUIDE.md"):
                t.add(p, p.relative_to(root.parent))
    print("\n" + wallet.table(a.ledger) + f"\n渡すファイル：{to}")
    if why:
        print(f"止まりました。{why[0]}")
    return bool(why)


if __name__ == "__main__":
    sys.exit(main())
