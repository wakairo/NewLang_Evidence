#!/usr/bin/env python3
"""The one example and its controls. usage: check.py NEWLANGC. The answer for the `assert` is got by trying all 65,536 inputs, not by a solver."""
import copy, os, subprocess, sys, tempfile
import items as T
cc = os.path.abspath(sys.argv[1]); H = os.path.dirname(os.path.abspath(__file__)); src = open(H + "/add.nl").read(); bad = 0
def rec(t, *more): p = tempfile.mkdtemp() + "/a.nl"; open(p, "w").write(t); return T.items(cc, p, more)
R, I = rec(src); N = next(i for i in I if I[i]["operation"] == "assert"); P = next(i for i in I if I[i]["operation"] == "+")
# counted from the source by hand, before the list was looked at: one `+` and one `assert` in add, nothing in go and main
want = [("add", "+", "3:19"), ("add", "assert", "3:24")]; got = sorted((x["function"], x["operation"], x["at"]) for x in I.values() if x["guarantee"] in ("arithmetic", "stop")); print("items", got); bad += got != want
assert all(a + b <= 200 for a in range(101) for b in range(101))          # every input that comes past the `if`
path = [{"says": "a <= 100 && b <= 100", "from": "path"}]; good = dict(item=N, pin=I[N]["pin"], shows="c <= 200", premises=path + [{"says": "c == a + b", "from": P}], result="proved", covers=None, by="全入力")
def say(name, answers, state, word, I=I, R=R):
    global bad
    n = next(i for i in I if I[i]["operation"] == "assert"); J, _ = T.judge(R, I, answers); ok = J[n][0] == state and word in J[n][1]; bad += not ok; print("ok  " if ok else "WRONG", name, "|", *J[n])
change = lambda **k: {**copy.deepcopy(good), **k}
say("the answer", [good], "shown", "全入力"); say("1: a question is dropped", [], "open", "誰も聞いていない")
R2, I2 = rec(src.replace("u8(100) && b", "u8(150) && b")); say("2: the answer is of another version", [good], "open", "別の版", I2, R2) if I2 and R2["accepted"] else print("    (that version is refused:", R2["accepted"], ")")
R3, I3 = rec(src.replace("u8(200)", "u8(199)")); say("2: the answer is of another version, where it is false", [good], "open", "別の版", I3, R3)
R4, I4 = rec(src, "--contracts", "assume"); say("2: the answer is of another setting", [good], "open", "別の設定", I4, R4)
say("3: what is to be shown is assumed", [change(premises=[{"says": "c<=200", "from": "outside"}])], "open", "そのもの")
say("3: the same in other words", [change(premises=[{"says": "200 >= c", "from": "outside"}])], "open", "誰も示していない")
say("a part only", [change(covers="a <= 50")], "part", "a <= 50"); say("a counterexample beside a success", [good, change(result="refuted", example="a=1")], "refuted", "調べる"); say("no answer in time", [change(result="timeout")], "open", "timeout")
two = src.replace("assert(c <= u8(200)); c", "assert(c <= u8(200)); assert(c <= u8(201)); c"); R5, I5 = rec(two); n = [i for i in I5 if I5[i]["operation"] == "assert"]; n.sort(key=lambda i: I5[i]["index"])
say("the condition of a later assert is used", [dict(good, item=n[0], pin=I5[n[0]]["pin"], premises=[{"says": "c <= 201", "from": n[1]}])], "open", "後で確かめる", I5, R5)
J, _ = T.judge(R5, I5, [dict(good, item=n[1], pin=I5[n[1]]["pin"], shows="c <= 201", premises=[{"says": "c <= 200", "from": n[0]}])]); ok = J[n[1]][0] == "open" and "まだ示されていない" in J[n[1]][1]; bad += not ok; print("ok  " if ok else "WRONG", "an earlier assert that nobody has shown |", *J[n[1]])
r = subprocess.run([sys.executable, "-B", H + "/items.py", "list", cc, "/dev/stdin"], input=src.replace("u8(100) && b", "u8(200) && b"), capture_output=True, text=True); p = tempfile.mkdtemp() + "/a.nl"; open(p, "w").write(src.replace("u8(100) && b", "u8(200) && b")); r = subprocess.run([sys.executable, "-B", H + "/items.py", "list", cc, p], capture_output=True, text=True); ok = "列挙はここで止まった" in r.stdout and r.returncode; bad += not ok; print("ok  " if ok else "WRONG", "a refused version |", r.stdout.splitlines()[-1] if r.stdout else r.stderr[-200:])
print("wrong:", bad)
