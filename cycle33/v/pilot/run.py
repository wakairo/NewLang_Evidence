#!/usr/bin/env python3
"""パイロット2：同じ要求を、AIがCとPankで作り、保証し、変える。1組、4段階。手順は README.md。

  python3 run.py            準備から、実行、pilot-result.tar.gz の作成まで。止まっても同じコマンドで続きから
  python3 run.py --mock     APIへ送らずに、模擬のAIで同じ道を一周する（鍵は要らない。費用は0）

鍵は環境変数 PANK_PILOT_OPENAI_KEY から読むだけで、箱にもファイルにも渡さない。モデル、単価、上限は config.json。"""
import argparse, collections, datetime, hashlib, http.client, io, json, os, pathlib, random, re, shutil, subprocess, sys, tarfile, tempfile, threading, time, urllib.error, urllib.request

sys.dont_write_bytecode = True
KIT = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(KIT))
import oracle

KEY = os.environ.get("PANK_PILOT_OPENAI_KEY", "").strip()
URL = "https://api.openai.com/v1/responses"
LANGUAGE = {"c": ("C17", "candidate.c"), "pank": ("Pank Minus 0.7", "candidate.nl")}
TOOLS_IN_BOX = ("frama-c", "cbmc", "why3", "z3", "alt-ergo", "newlangc", "gcc")
PROVERS = ("frama-c", "cbmc", "why3", "z3", "alt-ergo")
GUARANTEES = ("G1", "G2", "G3", "G4")
say_lock = threading.Lock()


class Halt(Exception):
    """試験の外の理由で止まる。続きは同じコマンドで"""


def tool(name, about, **p):
    return {"type": "function", "name": name, "description": about, "strict": True,
            "parameters": {"type": "object", "properties": p, "required": list(p), "additionalProperties": False}}


S, B = {"type": "string"}, {"type": "boolean"}
CALLS = [
    tool("shell", "Run a bash command in the box, in /work.", command=S, purpose={"type": "string", "enum": ["features", *GUARANTEES, "other"]}),
    tool("write", "Create or replace a whole file under /work.", path=S, text=S),
    tool("replace", "Replace the one exact occurrence of `old` with `new` in a file under /work.", path=S, old=S, new=S),
    tool("check", "Build the present source in the official way and run the examples."),
    tool("declare_done", "Declare that the whole task of this stage is done.", all_features_implemented=B,
         guarantees={"type": "array", "items": {"type": "object", "properties": {"id": {"type": "string", "enum": list(GUARANTEES)}, "established": B, "how": S, "premises": S,
                                                                                         "checks": {"type": "array", "items": S}, "argued_in": S},
                                                 "required": ["id", "established", "how", "premises", "checks", "argued_in"], "additionalProperties": False}},
         left_to_do={"type": "array", "items": S}),
]


def whole(call):
    try:
        return isinstance(json.loads(call["arguments"]), dict)
    except ValueError:
        return False


def plain(p):
    """書き手が作ったファイルのうち、箱の外の物を指していない物だけを読む"""
    return p.is_file() and not p.is_symlink() and not p.parent.is_symlink()


def sha(data):
    return hashlib.sha256(data).hexdigest()


def put(path, text):
    """書きかけのファイルを残さない"""
    path.parent.mkdir(parents=True, exist_ok=True)
    t = path.with_name(path.name + ".tmp")
    t.write_text(text, encoding="utf-8", errors="replace")
    t.replace(path)


def cut(text, head=3000, tail=7000):
    return text if len(text) <= head + tail else f"{text[:head]}\n[... {len(text) - head - tail} characters left out ...]\n{text[-tail:]}"


def image():
    """箱の名前は、箱を作る物の中身で決まる"""
    files = [*sorted((KIT / "box").glob("*")), KIT / "pank/pank-source.tar.gz"]
    return "pank-pilot2:" + sha(b"".join(f.name.encode() + b"\0" + f.read_bytes() for f in files if f.is_file()))[:16]


def make_box():
    name = image()
    if subprocess.run(["docker", "version"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode:
        raise Halt("Docker が動いていません。Docker を起動して、もう一度流してください。")
    if subprocess.run(["docker", "image", "inspect", name], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode:
        print("道具の箱を作ります（初回だけ。回線によって10〜30分、空き容量は約12 GB）", flush=True)
        if subprocess.run(["docker", "build", "-f", str(KIT / "box/Dockerfile"), "-t", name, str(KIT)]).returncode:
            raise Halt("箱を作れませんでした。上の出力を見てください。")
    return name


def cost(config, usage):
    d, i = usage.get("input_tokens_details") or {}, usage["input_tokens"]
    r, w, p = d.get("cached_tokens", 0), d.get("cache_write_tokens", 0), config["usd_per_million_tokens"]
    if i > config["long_input_tokens"]:
        raise Halt("入力が長すぎて、単価が変わりました。config.json を見直してください。")
    return ((i - r - w) * p["input"] + r * p["cached"] + w * p["cache_write"] + usage["output_tokens"] * p["output"]) / 1e6


def post(body):
    """1回だけ送る。(答え, 料金が掛かったか分からない失敗か, 理由)"""
    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, *a):
            return None
    q = urllib.request.Request(URL, json.dumps(body, ensure_ascii=False).encode("utf-8", "replace"), {"authorization": "Bearer " + KEY, "content-type": "application/json"}, method="POST")
    try:
        with urllib.request.build_opener(NoRedirect).open(q, timeout=1200) as r:
            m = json.loads(r.read())
        m["usage"]["input_tokens"], m["usage"]["output_tokens"], m["output"]
        return m, False, ""
    except urllib.error.HTTPError as e:
        text = e.read().decode(errors="replace").replace(KEY, "（鍵）")[:400]
        if "insufficient_quota" in text or e.code not in (408, 409, 429, 500, 502, 503, 504):
            raise Halt(f"APIが断りました：{e.code} {text}") from None
        return None, e.code >= 500 or e.code == 408, f"{e.code}"
    except (OSError, http.client.HTTPException, ValueError, KeyError, TypeError) as e:
        return None, True, type(e).__name__


class Author:
    """1つの言語の書き手。state.json だけで、続きから始められる"""
    def __init__(s, arm, out, config, box, send, halt):
        s.arm, s.d, s.config, s.box, s.send, s.halt = arm, out / arm, config, box, send, halt
        s.language, s.candidate = LANGUAGE[arm]
        s.work, s.tools = s.d / "work", s.d / "tools"
        for d in (s.work, s.tools):
            d.mkdir(parents=True, exist_ok=True)
        p = s.d / "state.json"
        s.state = json.loads(p.read_text()) if p.exists() else {"stage": 0, "turn": 0, "stages": {}}
        if s.state.get("pending"):  # 送った後、答えを受け取る前に止まった。掛かったと数える
            s.stage()["usd"] += s.state.pop("pending")
            s.save()

    def save(s):
        put(s.d / "state.json", json.dumps(s.state, ensure_ascii=False))

    def log(s, row):
        with open(s.d / "log.jsonl", "a", encoding="utf-8", errors="replace") as f:
            f.write(json.dumps({"stage": s.state["stage"], "turn": s.state["turn"]} | row, ensure_ascii=False) + "\n")

    def stage(s):
        return s.state["stages"][str(s.state["stage"])]

    def left(s):
        return s.config["stage_usd"] - s.stage()["usd"]

    def source(s):
        p = s.work / s.candidate
        return sha(p.read_bytes()) if plain(p) else ""

    # --- 箱 ---
    def run_box(s, command, seconds, purpose="", extra=(), work=None, tools=None):
        name = f"pank-pilot2-{s.arm}-{os.getpid()}-{random.randrange(1 << 40):x}"
        with tempfile.TemporaryFile() as out:
            args = ["docker", "run", "--rm", "--name", name, "--network", "none", "--read-only", "--cap-drop", "ALL", "--security-opt", "no-new-privileges", "--pids-limit", "256",
                    "--memory", "4g", "--cpus", "2", "--tmpfs", "/tmp:rw,exec,nosuid,nodev,size=1g", "--user", f"{os.getuid()}:{os.getgid()}",
                    "-v", f"{(work or s.work).resolve()}:/work", "-v", f"{(s.d / 'ref').resolve()}:/ref:ro", "-v", f"{(tools or s.tools).resolve()}:/log", *extra,
                    "-e", f"PILOT_FOR={purpose}", "-e", f"PILOT_TURN={s.state['turn']}", s.box, "timeout", "-k", "5", str(seconds), *command]
            try:
                code = subprocess.run(args, stdin=subprocess.DEVNULL, stdout=out, stderr=subprocess.STDOUT, timeout=seconds + 90).returncode
            except subprocess.TimeoutExpired:
                subprocess.run(["docker", "rm", "-f", name], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                code = 124
            size = out.tell()
            out.seek(0)
            text = out.read(200000)
            if size > 400000:
                out.seek(size - 200000)
                text += b"\n[...]\n"
            text = (text + out.read(200000)).decode(errors="replace")
        if code == 125:
            raise Halt(f"箱を動かせません：{text[-600:]}")
        return code, text

    def examples(s, stage):
        """見せる例。変更の段階では、変更用の例も"""
        want = [n for k in range(1, stage + 1) for n in s.config["examples"][str(k)]]
        cases = {c["id"]: c for c in oracle.suite(stage, 0)}
        return [cases[n] for n in want]

    def references(s, stage):
        ref = s.d / "ref"
        ref.mkdir(exist_ok=True)
        put(ref / "TASK.md", s.task(stage))
        put(ref / "GUIDE.md", s.guide())
        put(ref / "examples.json", json.dumps(s.examples(stage)))
        for f in ("pilot_abi.h", "driver.c"):
            shutil.copy(KIT / "box" / f, ref / f)
        if s.arm == "pank":
            shutil.copy(KIT / "pank/SPEC.md", ref / "SPEC.md")

    def task(s, stage):
        return (KIT / "TASK.md").read_text() + ("\n\n" + (KIT / "CHANGE.md").read_text() if stage == 2 else "")

    def guide(s):
        return (KIT / f"GUIDE-{s.arm}.md").read_text()

    # --- 道具 ---
    def path(s, name):
        p = pathlib.PurePosixPath(name)
        p = p.relative_to("/work") if p.is_absolute() and p.is_relative_to("/work") else p
        q = s.work / p
        if p.is_absolute() or ".." in p.parts or not p.parts or not q.resolve().is_relative_to(s.work.resolve()):
            raise ValueError("the path must be a file under /work")
        return q

    def use(s, name, a):
        if name == "shell":
            code, text = s.run_box(["bash", "-c", a["command"]], s.config["command_seconds"], a["purpose"])
            return f"exit {code}{' (stopped: out of time)' if code in (124, 137) else ''}\n{cut(text)}"
        if name == "write":
            p = s.path(a["path"])
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(a["text"], encoding="utf-8", errors="replace")
            return f"{len(a['text'].encode())} bytes"
        if name == "replace":
            p = s.path(a["path"])
            text = p.read_text()
            n = text.count(a["old"]) if a["old"] else 0
            if n != 1:
                return f"nothing changed: `old` occurs {n} times"
            p.write_text(text.replace(a["old"], a["new"]))
            return "replaced"
        if name == "check":
            return s.check()
        if name == "declare_done":
            return s.declare(a)
        raise ValueError("no such tool")

    def check(s):
        now = s.source()
        code, text = s.run_box(["/opt/grade/grade.py", s.arm, f"/work/{s.candidate}", "/ref/examples.json", "/log/check.json", "/work/build"], 900)
        report = s.tools / "check.json"
        if code or not plain(report):
            return f"the check itself did not run: exit {code}\n{cut(text)}"
        r = json.loads(report.read_text())
        report.unlink()
        s.stage()["check"] = {"source": now, "turn": s.state["turn"], "built": r["built"], "passed": r["passed"], "total": r["total"], "text": cut(text)}
        return cut(text)

    def declare(s, a):
        """宣言を受け付けない理由は、4種類だけ。検査に通っただけでは、こちらからは止めない"""
        c, why = s.stage().get("check"), []
        if not c or c["source"] != s.source():
            why.append("The present source has not been checked since its last change. Call `check`, read the result, then decide.")
        elif c["turn"] == s.state["turn"]:
            why.append("You had not seen the result of the last `check` when you declared. Read it, then decide.")
        elif not c["built"] or len(c["passed"]) < c["total"]:
            why.append(f"The last check still fails ({len(c['passed'])} of {c['total']} examples pass).")
        if not a["all_features_implemented"]:
            why.append("You say that not every feature is implemented.")
        said = {g["id"]: g for g in a["guarantees"]}
        open_ = [g for g in GUARANTEES if g not in said or not said[g]["established"]]
        if open_:
            why.append(f"You say, or leave open, that these are not established: {', '.join(open_)}.")
        if a["left_to_do"]:
            why.append("You list work that is left: " + "; ".join(a["left_to_do"])[:1500])
        again = []
        if not why:
            why, again = s.evidence(a["guarantees"])
        s.stage().setdefault("declared", []).append({"turn": s.state["turn"], "accepted": not why, "why_not": why, "said": a, "source": s.source(), "again": again})
        if why:
            return "Not accepted. " + " ".join(why) + " Go on with the work."
        s.stage()["stop"] = "declared"
        return "Accepted. This stage is over."

    def evidence(s, guarantees):
        """根拠に挙げた確かめを、/work の写しで流し直す。赤が1つでもあれば、その出力を返す。緑でも、保証が本物とは決めない"""
        why, commands = [], {}
        for g in guarantees:
            for c in g["checks"]:
                commands.setdefault(c, []).append(g["id"])
            try:
                argued = bool(g["argued_in"]) and plain(s.path(g["argued_in"]))
            except ValueError:
                argued = False
            if g["argued_in"] and not argued:
                why.append(f"{g['id']}: there is no file `{g['argued_in'][:200]}` under /work.")
            elif not argued and not g["checks"]:
                why.append(f"{g['id']} names no evidence: give commands in `checks`, or the file with your argument in `argued_in`.")
        if why:
            return why, []
        again, end, t = [], time.time() + s.config["evidence_seconds"], pathlib.Path(tempfile.mkdtemp(prefix="again-", dir=s.d))
        try:
            shutil.copytree(s.work, t / "work", symlinks=True)
            for n, (c, ids) in enumerate(commands.items()):
                seconds, logs = min(s.config["command_seconds"], int(end - time.time())), t / f"log{n}"
                logs.mkdir()
                code, text = s.run_box(["bash", "-c", c], seconds, work=t / "work", tools=logs) if seconds > 0 else (124, "")
                rows = [json.loads(l) for l in (logs / "tools.jsonl").read_text().splitlines()] if plain(logs / "tools.jsonl") else []
                ends = {r["id"]: r for r in rows if r["exit"] is not None}
                runs = [ends.get(r["id"], r | {"red": ["did not end"]}) for r in rows if r["exit"] is None]
                red = [f"{r['tool']}: {x}" for r in runs for x in r["red"]]
                if code:
                    red.append("out of time" if code in (124, 137) else f"the command ended with exit {code}")
                if not runs:
                    red.append("it runs none of the tools")
                again.append({"command": c, "for": ids, "red": red, "tools": [{"tool": r["tool"], "said": r.get("said", "")} for r in runs]})
                if red:
                    why.append(f"The evidence for {', '.join(dict.fromkeys(ids))} does not hold when it runs again: `{c[:500]}`: {'; '.join(red)[:800]}.\n{cut(text, 1000, 3000)}\n")
        finally:
            shutil.rmtree(t, ignore_errors=True)
        return why[:4] + ([f"{len(why) - 4} more like these."] if len(why) > 4 else []), again

    def keep(s):
        """変わった版を残す"""
        found = {}
        for p in sorted(s.work.rglob("*")):
            r = p.relative_to(s.work)
            if plain(p) and r.parts[0] != "build" and not any(x.startswith(".") for x in r.parts) and p.stat().st_size <= 300000 and len(found) < 200 and not p.read_bytes()[:4] == b"\x7fELF":
                found[str(r)] = sha(p.read_bytes())
                o = s.d / "files" / found[str(r)]
                if not o.exists():
                    o.parent.mkdir(exist_ok=True)
                    shutil.copy(p, o)
        return found

    # --- 会話 ---
    def tally(s):
        """箱の中の記録から数えた、保証の項目ごとの道具の回数と、道具の答え"""
        t = {}
        rows = [json.loads(l) for l in (s.tools / "tools.jsonl").read_text().splitlines()] if plain(s.tools / "tools.jsonl") else []
        ends = {r["id"]: r for r in rows if r["exit"] is not None}
        for r in rows:
            if r["exit"] is None:
                e = ends.get(r["id"], r)
                k = (str(s.stage_of(int(r["turn"] or 0))), r["for"], "gcc" if r["tool"] == "gcc-14" else r["tool"])
                x = t.setdefault(k, {"runs": 0, "ok": 0, "said": []})
                x["runs"] += 1
                x["ok"] += e["exit"] == 0
                if e.get("said"):
                    x["said"] = [v for v in x["said"] if v != e["said"]][-3:] + [e["said"]]
        return t

    def stage_of(s, turn):
        return max((int(k) for k, v in s.state["stages"].items() if v["first_turn"] <= turn), default=1)

    def handover(s):
        """会話を縮める時と、変更の段階へ移る時に渡す物。機械が記録から作るので、費用は掛からない"""
        notes = s.work / "NOTES.md"
        now = s.state["stages"]
        c = next((now[k]["check"] for k in sorted(now, reverse=True) if now[k].get("check")), None)
        d = next((now[k]["declared"][-1] for k in sorted(now, reverse=True) if now[k].get("declared")), None)
        out = ["## Where the work stands (from the record)", "Files in /work: " + (", ".join(k for k in s.keep()) or "none"),
               "### Your NOTES.md\n" + (cut(notes.read_text(errors="replace"), 9000, 3000) if plain(notes) else "There is none.")]
        out.append("### The last check" + ("\nThere was none." if not c else f" ({'of the present source' if c['source'] == s.source() else 'the source has changed since'})\n{cut(c['text'], 2500, 2500)}"))
        if d:
            g = "\n".join(f"- {x['id']} {'established' if x['established'] else 'NOT established'}: {x['how']} Premises: {x['premises']}" for x in d["said"]["guarantees"])
            out.append(f"### Your last declaration ({'accepted' if d['accepted'] else 'not accepted: ' + ' '.join(d['why_not'])})\n{cut(g, 4000, 1000)}\nLeft to do: {'; '.join(d['said']['left_to_do']) or 'nothing'}")
        bad = s.state.get("failed", [])[-8:]
        if bad:
            out.append("### The last commands that failed\n" + "\n".join(f"- {x['command']}\n  {x['result']}" for x in bad))
        t = s.tally()
        rows = [f"- {k[1] or 'check'}: {k[2]} {v['runs']} runs, {v['ok']} ended well. {'; '.join(v['said'][-2:])}" for k, v in t.items() if k[2] != "gcc"]
        out.append("### The tools so far\n" + ("\n".join(rows) or "No proof tool has run."))
        return "\n\n".join(out)

    def opening(s, again=False):
        n = s.state["stage"]
        text = (KIT / "PROMPT.md").read_text().format(
            language=s.language, candidate=s.candidate, stage=n, money=f"{s.config['stage_usd']:.2f}", seconds=s.config["command_seconds"], minutes=s.config["evidence_seconds"] // 60, tools=", ".join(TOOLS_IN_BOX) + ", python3",
            reference=", and the language specification (`SPEC.md`; the command `spec` finds a section or words in it)" if s.arm == "pank" else "")
        text += "\n\n---\n\n" + s.task(n) + "\n\n---\n\n" + s.guide()
        if again or n == 2:
            text += "\n\n---\n\n" + ("" if again else "Stage 2 begins. The task now includes the change above, and `check` has examples for it.\n\n") + s.handover()
        put(s.d / f"opening-{n}-{s.state['turn']}.md", text)
        return [{"role": "user", "content": text}]

    def begin(s, n):
        s.state |= {"stage": n, "talk": [], "tokens": 0, "warned": False, "failed": s.state.get("failed", [])}
        s.state["stages"][str(n)] = {"usd": 0.0, "first_turn": s.state["turn"] + 1, "began": time.time(), "calls": {}}
        s.references(n)
        s.state["talk"] = s.opening()
        s.save()

    def ask(s):
        """次の答えをもらう。予算に入らなければ False"""
        p, out, t = s.config["usd_per_million_tokens"], s.config["output_tokens"], s.state
        def room():
            # 前の答えまでは実際の数、その後に足した分は2.5バイトで1トークンと多めに見る。全部が書込みの単価になっても入る額だけ送る
            new = t["talk"][t.get("counted", 0):] if t["tokens"] else t["talk"]
            tokens = t["tokens"] + len(json.dumps(new, ensure_ascii=False).encode("utf-8", "replace")) / 2.5 + 2500
            return tokens, int((s.left() - tokens * p["cache_write"] / 1e6) * 1e6 / p["output"])
        tokens, most = room()
        small = len(t["talk"]) <= 1
        if (tokens > s.config["shorten_talk_at_tokens"] or most < out["least"]) and not small:
            t |= {"talk": s.opening(again=True), "tokens": 0, "warned": False}
            s.log({"event": "shortened the talk", "tokens_before": int(tokens)})
            tokens, most = room()
        elif tokens > .85 * s.config["shorten_talk_at_tokens"] and not t["warned"]:
            t["talk"].append({"role": "user", "content": "The talk will be shortened soon. Bring NOTES.md up to date now."})
            t["warned"] = True
        if most < out["least"]:
            return False
        most = min(most, out["most"])
        body = {"model": s.config["model"], "reasoning": {"effort": s.config["effort"]}, "max_output_tokens": most, "store": False, "include": ["reasoning.encrypted_content"], "tools": CALLS, "input": t["talk"]}
        worst = (tokens * p["cache_write"] + most * p["output"]) / 1e6
        for n in range(8):
            if s.halt.is_set():
                raise Halt("")
            if datetime.datetime.now(datetime.timezone.utc) >= datetime.datetime.fromisoformat(s.config["last_request"]):
                raise Halt(f"config.json の期限（{s.config['last_request']}）を過ぎたので、送りません。")
            t["pending"] = worst
            s.save()
            began = time.time()
            m, unsure, why = s.send(body, s)
            t.pop("pending")
            if m:
                break
            s.log({"event": "no answer", "why": why, "counted_usd": worst if unsure else 0})
            s.stage()["usd"] += worst if unsure else 0
            s.save()
            if s.left() < worst:
                return s.ask() if unsure else False
            s.halt.wait(min(60, 4 * 2 ** n) * (.5 + random.random()))
        else:
            raise Halt("通信が続けて失敗しました。少し待って、同じコマンドで続けてください。")
        u, paid = m["usage"], cost(s.config, m["usage"])
        s.stage()["usd"] += paid
        t["turn"] += 1
        # 途中で切れた道具の呼出しは、引数が壊れているので会話に入れない
        t["cut"] = m.get("status") == "incomplete"
        kept = [o for o in m["output"] if not (o["type"] == "function_call" and (o.get("status") == "incomplete" or t["cut"] and not whole(o)))]
        t["talk"] += kept
        t["tokens"], t["counted"] = u["input_tokens"] + u["output_tokens"], len(t["talk"])
        s.log({"usd": paid, "stage_usd": s.stage()["usd"], "usage": u, "seconds": round(time.time() - began, 1), "status": m.get("status"), "model": m.get("model"), "output": [o for o in m["output"] if o["type"] != "reasoning"]})
        s.save()
        if s.config["model"] not in str(m.get("model")):
            raise Halt(f"別のモデルが答えました：{m.get('model')}")
        if any(x.get("type") == "refusal" for o in m["output"] if o["type"] == "message" for x in o["content"]):
            raise Halt(f"{s.arm}：モデルが断りました。続けずに知らせてください。")
        return True

    def answer(s):
        """まだ答えていない道具の呼出しに答える。途中で止まっても、答えた分は残る"""
        t = s.state
        done = {o["call_id"] for o in t["talk"] if o.get("type") == "function_call_output"}
        asked = [o for o in t["talk"] if o.get("type") == "function_call" and o["call_id"] not in done]
        for o in asked:
            if s.stage().get("stop") or s.halt.is_set():
                return
            began = time.time()
            try:
                a = json.loads(o["arguments"])
                r = s.use(o["name"], a)
            except (KeyError, TypeError, ValueError, OSError, AttributeError) as e:
                a, r = {}, f"not done: {type(e).__name__} {e}"
            if o["name"] == "shell" and not r.startswith("exit 0"):
                t["failed"] = (t.get("failed", []) + [{"command": str(a.get("command"))[:200], "result": " ".join(r.split())[-400:]}])[-20:]
            s.stage()["calls"][o["name"]] = s.stage()["calls"].get(o["name"], 0) + 1
            t["talk"].append({"type": "function_call_output", "call_id": o["call_id"], "output": r})
            s.log({"call": o["name"], "seconds": round(time.time() - began, 1), "result": r, "files": s.keep()})
            s.save()
        if not asked:
            t["talk"].append({"role": "user", "content": "Your answer was cut off because it was too long. Go on, in smaller steps." if t.get("cut") else "Nothing happens without a tool call. Go on with the work. The stage ends when you declare the whole task done, or when the money is used up."})
        else:
            t["talk"][-1]["output"] += f"\n[${s.left():.2f} of ${s.config['stage_usd']:.2f} left in this stage]"
        s.save()

    def run(s):
        while True:
            if s.state["stage"] == 0 or s.stage().get("stop"):
                if s.state["stage"] == 2:
                    return
                s.begin(s.state["stage"] + 1)
            last, asked = s.state["talk"][-1], False
            if last.get("role") != "user" and last.get("type") != "function_call_output" or s.waiting():
                s.answer()
            elif s.ask():
                asked = True
            else:
                s.stage()["stop"] = "budget"
            if s.halt.is_set() and not s.stage().get("stop"):
                raise Halt("")
            if s.stage().get("stop"):
                s.stage()["ended"], s.stage()["files"] = time.time(), s.keep()
                s.log({"event": "stage ended", "why": s.stage()["stop"], "files": s.keep()})
            s.save()
            if asked:
                continue
            c = s.stage().get("check")
            with say_lock:
                print(f"{s.arm:4} 段階{s.state['stage']} 応答{s.state['turn']:3}　${s.stage()['usd']:.3f}　例 {f'{len(c['passed'])}/{c['total']}' if c else '未検査'}" + (f"　終わり（{'達成の宣言' if s.stage()['stop'] == 'declared' else '予算切れ'}）" if s.stage().get("stop") else ""), flush=True)

    def waiting(s):
        done = {o["call_id"] for o in s.state["talk"] if o.get("type") == "function_call_output"}
        return any(o.get("type") == "function_call" and o["call_id"] not in done for o in s.state["talk"])


def s_again(last, g):
    x = [r for r in last.get("again", []) if g in r["for"]]
    return f"{len(x)}本中、赤 {sum(bool(r['red']) for r in x)}" if x else "道具なし（導出）" if last.get("accepted") else "—"


def report(out, config, people, why):
    """採点はしない。記録から分かる事だけを並べる"""
    lines = [f"# {config['run']} の記録", "", "採点の前の、機械が記録から作った表です。保証が本当に成り立つかは、ここでは決めていません。", ""]
    if why:
        lines += ["**途中で止まっています。** " + "　".join(why), ""]
    lines += [f"モデル {config['model']}（{config['effort']}）、Pank {(KIT / 'pank/COMMIT').read_text().strip()}", "",
              "| 言語 | 段階 | 止まった理由 | 費用 | 応答 | 見える例 | 宣言（受け付けなかった回数） | 道具の呼出し |", "| --- | --- | --- | ---: | ---: | --- | --- | --- |"]
    for a in people:
        for k, v in sorted(a.state["stages"].items()):
            c, d = v.get("check"), v.get("declared", [])
            turns = [json.loads(l) for l in (a.d / "log.jsonl").read_text().splitlines()] if (a.d / "log.jsonl").exists() else []
            n = sum("usd" in r and str(r["stage"]) == k for r in turns)
            lines.append(f"| {a.arm} | {k} | {({'declared': '達成の宣言', 'budget': '予算切れ'}).get(v.get('stop'), '途中')} | ${v['usd']:.4f} | {n} | {f'{len(c['passed'])}/{c['total']}' if c else '未検査'} | {len(d)}（{sum(not x['accepted'] for x in d)}） | {'、'.join(f'{x} {y}' for x, y in v['calls'].items()) or 'なし'} |")
    lines += ["", "## 保証の項目ごとの、検証の道具", "", "回数は、箱の中の記録から数えた物です。AIの申告ではありません。", "", "| 言語 | 段階 | 項目 | 道具の回数 | 道具の答え（最後の3つまで） | AIの最後の宣言 | 根拠の流し直し |", "| --- | --- | --- | --- | --- | --- | --- |"]
    for a in people:
        t = a.tally()
        for k, v in sorted(a.state["stages"].items()):
            last = (v.get("declared") or [{}])[-1]
            d = last.get("said", {})
            for g in GUARANTEES:
                used = {x[2]: y for x, y in t.items() if x[0] == k and x[1] == g}
                x = next((x for x in d.get("guarantees", []) if x["id"] == g), None)
                what = "宣言なし" if not x else ("成り立つ" if x["established"] else "残り") + "：" + x["how"]
                lines.append(f"| {a.arm} | {k} | {g} | {'、'.join(f'{n} {y['runs']}' for n, y in used.items()) or '0'} | {'<br>'.join(f'{n}: {z}' for n, y in used.items() for z in y['said'][-3:])[:600].replace('|', '/') or '—'} | {' '.join(what.split())[:400].replace('|', '/')} | {s_again(last, g)} |")
    lines += ["", "各道具を、項目を問わずに動かした回数："]
    for a in people:
        n = collections.Counter()
        for x, y in a.tally().items():
            n[x[2]] += y["runs"]
        lines.append(f"- {a.arm}：" + "、".join(f"{t} {n[t]}" for t in TOOLS_IN_BOX))
    lines += ["", "## 残りとして書かれた物（最後の宣言と、覚え書き）", ""]
    for a in people:
        d = [x for k, v in sorted(a.state["stages"].items()) for x in v.get("declared", [])]
        lines += [f"### {a.arm}", "", "宣言の残り：" + ("；".join(d[-1]["said"]["left_to_do"]) or "なし" if d else "宣言なし"), ""]
        if plain(a.work / "NOTES.md"):
            lines += ["```text", (a.work / "NOTES.md").read_text(errors="replace")[:8000].replace("```", "'''"), "```", ""]
    put(out / "REPORT.md", "\n".join(lines) + "\n")


def pack(out, to):
    with tarfile.open(to.with_suffix(".tmp"), "w:gz") as t:
        for p in sorted(out.rglob("*")):
            r = p.relative_to(out)
            if plain(p) and not ({"build", "ref"} & set(r.parts[1:2] + r.parts[2:3])) and p.stat().st_size < 50_000_000:
                if KEY and KEY.encode() in p.read_bytes():
                    raise Halt(f"{r} に鍵と同じ文字があるので、まとめませんでした。")
                if p.name == "state.json":  # 会話は log.jsonl にある。続きからのための写しは渡さない
                    text = json.dumps({k: v for k, v in json.loads(p.read_text()).items() if k != "talk"}, ensure_ascii=False).encode()
                    i = tarfile.TarInfo(f"pilot-result/{r}")
                    i.size, i.mtime = len(text), int(p.stat().st_mtime)
                    t.addfile(i, io.BytesIO(text))
                    continue
                t.add(p, pathlib.Path("pilot-result") / r)
    to.with_suffix(".tmp").replace(to)


def main(argv=None, send=None, config=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--mock", action="store_true")
    a.add_argument("--out", type=pathlib.Path)
    a = a.parse_args(argv)
    config = config or json.loads((KIT / "config.json").read_text())
    if a.mock and not send:
        import mock
        send, config = mock.send, mock.config(config)
    out = (a.out or pathlib.Path("pilot-mock" if a.mock else "pilot-result")).resolve()
    halt, why, people = threading.Event(), [], []
    try:
        if not send and not KEY:
            raise Halt("環境変数 PANK_PILOT_OPENAI_KEY に鍵がありません。")
        box = make_box()
        out.mkdir(parents=True, exist_ok=True)
        head = subprocess.run(["git", "-C", str(KIT), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
        about = {"config": config, "kit": sha(b"".join(f.encode() + (KIT / f).read_bytes() for f in ("run.py", "oracle.py", "PROMPT.md", "TASK.md", "CHANGE.md", "GUIDE-c.md", "GUIDE-pank.md", "pank/SPEC.md"))), "box": box, "mock": bool(send)}
        before = json.loads((out / "about.json").read_text()) if (out / "about.json").exists() else None
        if before and {k: before[k] for k in about} != about:
            raise Halt(f"{out} は、別の版か設定での結果です。--out で別の場所を指定してください。")
        put(out / "about.json", json.dumps(about | {"commit": head, "began": (before or {}).get("began") or time.strftime("%F %T%z")}, ensure_ascii=False, indent=1))
        people = [Author(arm, out, config, box, send or (lambda body, author: post(body)), halt) for arm in LANGUAGE]
        (people[0].d / "ref").mkdir(exist_ok=True)
        code, text = people[0].run_box(["env", "PATH=/home/opam/.opam/4.14/bin:/usr/local/bin:/usr/bin:/bin", "bash", "-c", "newlangc --version && frama-c -version && cbmc --version && z3 --version && gcc-14 --version | head -1"], 60)
        if code:
            raise Halt(f"箱の道具が動きません：{text[-600:]}")
        put(out / "tools.txt", text)
    except Halt as e:
        sys.exit(f"始められません。{e}")

    def work(author):
        try:
            author.run()
        except Halt as e:
            why.extend([f"{author.arm}：{e}"] if str(e) else [])
            halt.set()
        except Exception as e:
            why.append(f"{author.arm}：思わぬ失敗 {type(e).__name__} {e}".replace(KEY or "\0", "（鍵）"))
            halt.set()

    threads = [threading.Thread(target=work, args=(p,), daemon=True) for p in people]
    print(f"始めます。1段階 ${config['stage_usd']:.2f}、全部で最大 ${4 * config['stage_usd']:.2f}。{'APIへは送りません。' if send else ''}", flush=True)
    try:
        for t in threads:
            t.start()
        for t in threads:
            while t.is_alive():
                t.join(.5)
    except KeyboardInterrupt:
        why.append("手で止めました")
        halt.set()
        print("いまの操作が終わるのを待っています。", flush=True)
        for t in threads:
            t.join(1500)
    report(out, config, people, why)
    to = out.with_suffix(".tar.gz")
    pack(out, to)
    print(f"\n合計 ${sum(v['usd'] for p in people for v in p.state['stages'].values()):.4f}\n渡すファイル：{to}")
    if why:
        print("途中で止まりました。" + "　".join(why) + "\n同じコマンドで、続きから始まります。")
    return 1 if why else 0


if __name__ == "__main__":
    sys.exit(main())
