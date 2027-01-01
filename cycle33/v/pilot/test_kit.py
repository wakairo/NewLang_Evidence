#!/usr/bin/env python3
"""鍵なしの試験。APIへは何も送らない：python3 test_kit.py（約2分。箱が無ければ、先に作る）"""
import json, pathlib, re, shutil, sys, tarfile, tempfile, threading

sys.dont_write_bytecode = True
import mock, oracle, run

KIT = run.KIT
REAL = json.loads((KIT / "config.json").read_text())
T = pathlib.Path(tempfile.mkdtemp(prefix="pilot2-test-"))
bad = []


def ok(what, good):
    print("よし" if good else "だめ", what, flush=True)
    bad.extend([] if good else [what])


def author(arm="c", config=REAL, send=None, where="one"):
    a = run.Author(arm, T / where, config, run.make_box(), send or mock.send, threading.Event())
    if not a.state["stage"]:
        a.begin(1)
    return a


def log(out, arm):
    return [json.loads(l) for l in (out / arm / "log.jsonl").read_text().splitlines()]


print("1. 模擬のAIの一周")
run.KEY = "sk-test-not-a-key-0123456789"
m1 = T / "m1"
ok("最後まで流れて tar.gz ができる", run.main(["--out", str(m1)], mock.send, mock.config(REAL)) == 0 and m1.with_suffix(".tar.gz").exists())
for arm in ("c", "pank"):
    st = json.loads((m1 / arm / "state.json").read_text())["stages"]
    d = st["1"]["declared"]
    want = ["had not seen the result", "last check still fails", "not been checked since", "not every feature", "list work that is left", "names no evidence", "does not hold when it runs again"]
    ok(f"{arm}：受け付けない宣言7つに、理由を返して続けさせた", [any(w in " ".join(x["why_not"]) for x in [y]) for w, y in zip(want, d)] == [True] * 7 and len(d) == 8 and "G3" in " ".join(d[3]["why_not"]))
    ok(f"{arm}：検査に通った後も働けて、達成の宣言で段階1が終わる", d[7]["accepted"] and st["1"]["stop"] == "declared" and d[7]["turn"] - st["1"]["check"]["turn"] >= 6)
    ok(f"{arm}：緑の根拠は通し、赤い根拠だけを名指しで断った", [bool(x["red"]) for x in d[6]["again"]] == [False, True] and not d[7]["again"][0]["red"])
    ok(f"{arm}：段階2の止まり方", st["2"]["stop"] == {"c": "declared", "pank": "budget"}[arm])
    ok(f"{arm}：どの段階も上限を超えない", all(x["usd"] <= REAL["stage_usd"] for x in st.values()))
    two = min((m1 / arm).glob("opening-2-*.md"), key=lambda p: int(p.stem.split("-")[2])).read_text()
    ok(f"{arm}：初版の判断、診断、宣言、道具の記録が、段階2の初めに渡る", all(w in two for w in ("MOCK-DECISION", "EXAMPLES 1 of 1", "last declaration (accepted)", "--no-such-option", "G1: " + ("frama-c" if arm == "c" else "why3") + " 2 runs")))
    ok(f"{arm}：段階2では、変更用の例も走る", st["2"]["check"]["total"] == 2)
    ok(f"{arm}：道具の回数が、項目ごとに記録に載る", re.search(rf"\| {arm} \| 1 \| G1 \| {'frama-c' if arm == 'c' else 'why3'} 2 \|", (m1 / "REPORT.md").read_text()) and f"| {arm} | 1 | G4 | 0 |" in (m1 / "REPORT.md").read_text())
with tarfile.open(m1.with_suffix(".tar.gz")) as t:
    ok("鍵が、渡すファイルに入らない", not any(run.KEY.encode() in t.extractfile(x).read() for x in t if x.isfile()))

print("2. 途中で止まっても、続きから")
count = [0]


def stops(body, a):
    count[0] += 1
    if count[0] in (5, 9):
        raise run.Halt("試験の停止")
    return (None, True, "502") if count[0] == 12 else mock.send(body, a)


m2 = T / "m2"
# 単価の高いモデルでは、失った3回だけで予算が尽きうる。ここで見るのは続き方なので、上限だけを広げる
WIDE = mock.config(REAL) | {"stage_usd": 2 * REAL["stage_usd"]}
codes = [run.main(["--out", str(m2)], stops, WIDE) for _ in range(3)]
s1, s2 = ({a: json.loads((m / a / "state.json").read_text())["stages"] for a in ("c", "pank")} for m in (m1, m2))
ok("2回止まり、3回目で終わる", codes == [1, 1, 0])
ok("宣言と道具の呼出しは、止まらなかった時と同じ", all(len(s1[a]["1"]["declared"]) == len(s2[a]["1"]["declared"]) and s1[a]["1"]["calls"] == s2[a]["1"]["calls"] for a in s1))
ok("答えを受け取れなかった3回は、掛かったと数える", sum(s2[a]["1"]["usd"] - s1[a]["1"]["usd"] for a in s1) > .3)
ok("それでも上限を超えない", all(x["usd"] <= WIDE["stage_usd"] for a in s2.values() for x in a.values()))

print("3. 本物の設定での、例と秘密")
a = author()
seen = "\n".join(p.read_text() for p in (a.d / "ref").iterdir()) + next(a.d.glob("opening-1-*.md")).read_text()
ok("段階1では、変更の中身が見えない", not re.search(r"RETIRE|historical|[Oo]pcode 11|Phase 2 change", seen))
ok("見える例は、診断17項目の全部を1つ以上含む", {re.match(r"\d[a-d]", x)[0] for v in REAL["examples"].values() for x in v} == {c["id"].split(".")[0] for c in oracle.suite(2, 0)})
shutil.copy(KIT / "controls/releases-right.c", a.work / "candidate.c")
text = a.check()
ok("落ちた例は、違った操作の期待と実際を返す", "COMMIT(0, 0, 0, 0, 0): wanted OK" in text and "got OOM" in text)
a.state["stages"]["1"]["stop"] = "budget"
a.begin(2)
a.check()
ok("段階2では、変更の中身と、変更用の例が見える", "RETIRE" in (a.d / "ref/TASK.md").read_text() and {c["id"] for c in json.loads((a.d / "ref/examples.json").read_text())} >= set(REAL["examples"]["2"]))
ok("変更を作っていない候補は、変更用の例で落ちる", not set(REAL["examples"]["2"]) & set(a.stage()["check"]["passed"]))

print("4. Cの 1c.5")
case = [c for c in oracle.suite(1, 0) if c["id"] == "1c.5"]
for name, good in (("releases-right", True), ("releases-old", False)):
    for seed in (0, 7):
        put = [c | {"needs": []} for c in oracle.suite(1, seed) if c["id"] in ("1c.3", "1c.4", "1c.5")]
        run.put(a.d / "ref/one.json", json.dumps(put))
        shutil.copy(KIT / f"controls/{name}.c", a.work / "candidate.c")
        a.run_box(["/opt/grade/grade.py", "c", "/work/candidate.c", "/ref/one.json", "/log/one.json"], 300)
        r = json.loads((a.tools / "one.json").read_text())["cases"]
        ok(f"{name}（種 {seed}）は 1c.5 に{'通る' if good else '落ちる'}。答えの行は、どちらも正しい",
           all((r["1c.5"][m] is None) == good for m in r["1c.5"]) and not any(r["1c.3"].values()) and not any(r["1c.4"].values()) and (good or "new=false" in r["1c.5"]["normal"]))

print("5. 手引きと仕様書の引き方")
(a.work / "g.h").write_text("#include <stdint.h>\nuint64_t host_next(uint64_t i);\nvoid host_put(uint64_t k, uint64_t v);\n")
(a.work / "g.nl").write_text("\n".join(re.findall(r"```pank\n(.*?)```", (KIT / "GUIDE-pank.md").read_text(), re.S)))
c = (KIT / "GUIDE-c.md").read_text()
for k, f in (("c wp", "wp.c"), ("c cbmc", "cb.c"), ("why3", "w.mlw")):
    (a.work / f).write_text(re.search(rf"```{k}\n(.*?)```", c, re.S)[1])
line = lambda start: next(x for x in re.findall(r"`([^`\n]+)`", c) if x.startswith(start))
code, out = a.run_box(["bash", "-c", "newlangc --errors=some --contracts=check --emit-c-library /tmp/g g.nl --c-header g.h && echo PANK-OK; " + line("frama-c -wp").replace("file.c", "wp.c") + "; "
                       + line("cbmc --function").replace("file.c", "cb.c") + "; why3 prove -P z3 w.mlw; why3 prove -P alt-ergo w.mlw"], 300)
ok("Pankの手引きの例は、全部コンパイラを通る", "PANK-OK" in out)
g = (KIT / "GUIDE-pank.md").read_text()
(a.work / "put.nl").write_text(re.search(r"```pank wp\n(.*?)```", g, re.S)[1])
(a.work / "evidence").mkdir(exist_ok=True)
(a.work / "evidence/put.py").write_text(re.search(r"```python wp\n(.*?)```", g, re.S)[1])
(a.work / "put.h").write_text("#include <stdint.h>\nuint64_t host_digit(uint64_t i);\n")
wp = re.search(r"`(frama-c -wp -wp-rte [^`]+)`", g)[1]
emit = "newlangc --contracts=check --emit-c-library /tmp/out put.nl --c-header put.h; "
weak = "sed 's/result < 10/result < 11/' -i evidence/put.py; "
wide = "sed 's/return ((_Bool)1);/nl_local_4->f0.length = 0; return ((_Bool)1);/' -i /tmp/out.c; "
parts = [a.run_box(["bash", "-c", x], 300)[1] for x in (emit + wp, emit + wide + wp, weak + emit + wp)]
open_ = [re.search(r"Proved goals:\s+(\d+) / (\d+)", x) for x in parts]
ok("Pankの手引きの証明（assert、外の関数の前提、失敗時に変えない事）は、全部の入力で通る", open_[0] and open_[0][1] == open_[0][2] == "39")
ok("余分な書込みを足すか、前提を弱めると、その証明は通らない", all(m and int(m[1]) < int(m[2]) for m in open_[1:]))
print("   道具の答えの読み方")
(a.work / "red").mkdir(exist_ok=True)
for f, text in {"t.mlw": "theory T\n use int.Int\n goal a: forall x. x > 0\n goal b: 1 < 2\nend\n", "v.mlw": "theory V\n use int.Int\n goal b: 1 < 2\nend\n", "s.smt2": "(declare-const x Int)(assert (> x 0))(check-sat)\n",
                "u.smt2": "(assert false)(check-sat)\n", "g.ae": "goal g: 1 < 0\n", "h.ae": "goal h: 0 < 1\n", "e.c": "int main(void) { int a[2] = {0}; volatile int i = 3; return a[i]; }\n",
                "k.c": "int main(void) { int a[2] = {0}; return a[1]; }\n", "l.c": "#include <stdlib.h>\nint f(void) { int *p = malloc(4); if (!p) return 1; return 0; }\n"}.items():
    (a.work / "red" / f).write_text(text)
CASES = {"why3 prove -P z3 red/t.mlw": 1, "why3 prove red/v.mlw": 1, "why3 prove -P z3 red/v.mlw": 0, "z3 red/s.smt2": 1, "z3 red/u.smt2": 0, "alt-ergo red/g.ae": 1, "alt-ergo red/h.ae": 0,
         "frama-c -eva red/e.c": 1, "frama-c -eva red/k.c": 0, "frama-c -wp red/k.c": None, "cbmc red/e.c --bounds-check": 1, "cbmc red/k.c --bounds-check": 0, "gcc-14 -fanalyzer -c red/l.c -o /tmp/l.o": 1,
         "gcc-14 -c red/k.c -o /tmp/k.o": 0, "newlangc --check put.nl": 0, "newlangc --check red/k.c": 1, "echo fine": 1}
give = lambda checks, argued="": [{"id": "G1", "checks": list(checks), "argued_in": argued}]
_, again = a.evidence(give(c + "; true" for c in CASES))
wrong = [(r["command"], r["red"]) for r, w in zip(again, CASES.values()) if w is not None and bool(r["red"]) != bool(w)]
print("  ", wrong) if wrong else None
ok("終了コードを隠しても、未証明、警報、時間切れ、unknown、空の確かめを赤と読み、通った物は緑と読む", len(again) == len(CASES) and not wrong)
before = a.source()
why, _ = a.evidence(give(["echo > candidate.c; newlangc --check put.nl"]))
ok("流し直しは写しで行い、書き手のファイルを変えない", not why and a.source() == before)
ok("無いファイルを根拠に挙げた宣言は断る", "no file" in a.evidence(give([], "nowhere.md"))[0][0])
a.config = a.config | {"command_seconds": 3}
ok("時間切れの根拠は断る", "out of time" in a.evidence(give(["cbmc --version; sleep 30"]))[0][0])
ok("Cの手引きの例は、書いてある命令で証明される", "Proved goals:   32 / 32" in out and "VERIFICATION SUCCESSFUL" in out and out.count("is: Valid") == 2)
p = author("pank", where="p")
code, out = p.run_box(["bash", "-c", "spec | head -3; spec 25.2 | head -3; spec -s heap release | head -3"], 60)
ok("仕様書を、一覧、節、言葉で引ける", "Pank Minus" in out and "## 25.2" in out and out.count("==") >= 1)

print("6. 壊れた答えと、箱の外を指すファイル")
secret = T / "secret.txt"
secret.write_text("OUTSIDE")
(p.work / "NOTES.md").symlink_to(secret)
ok("箱の外を指す覚え書きは読まない", "OUTSIDE" not in p.handover())
(p.work / "NOTES.md").unlink()
try:
    p.use("write", {"path": "../../x", "text": ""})
    ok("箱の外へは書けない", False)
except ValueError:
    ok("箱の外へは書けない", True)
U = {"input_tokens": 1000, "output_tokens": 10}
p.send = lambda body, a: ({"status": "incomplete", "model": body["model"], "usage": U, "output": [{"type": "function_call", "call_id": "x", "name": "write", "arguments": '{"path": "a', "status": "incomplete"}]}, False, "")
p.ask()
p.answer()
ok("途中で切れた答えは、短く分けるように頼んで続ける", "cut off" in p.state["talk"][-1]["content"] and not any(o.get("type") == "function_call" for o in p.state["talk"]))
(p.work / "NOTES.md").write_text("KEEP-THIS")
p.state["tokens"], p.state["counted"] = REAL["shorten_talk_at_tokens"] + 1, len(p.state["talk"])
p.ask()
ok("長くなった会話は、覚え書きを残して縮む", "KEEP-THIS" in p.state["talk"][0]["content"])

shutil.rmtree(T)
print("\n全部よし" if not bad else f"\nだめ：{len(bad)}　" + "、".join(bad))
sys.exit(bool(bad))
