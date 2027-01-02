#!/usr/bin/env python3
"""Runs remaining.py on examples.py and later.py and compares it with what was fixed. usage: judge.py NEWLANGC [REMAINING.py] [-v]"""
import importlib.util, os, subprocess, sys
import examples as X, later
v = "-v" in sys.argv; a = [x for x in sys.argv[1:] if x != "-v"]; p = a[1] if len(a) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "remaining.py")
m = importlib.util.spec_from_file_location("remaining", p); M = importlib.util.module_from_spec(m); m.loader.exec_module(M); cc = os.path.abspath(a[0]); T = dict(lie=0, missed=0, place=0, callers=0, count=0, more=0); n = 0
def holds(f, c):
    """Whether what is told as known says c, by what was told itself: the same words, or a tighter bound."""
    k = f["known"] or []
    if c in k: return True
    l, op, r = M.sides(c); num = lambda t: int(t[t.index("(") + 1:-1]) if t[-1] == ")" and t[t.index("(") + 1:-1].isdigit() else None
    return op == "<=" and num(r) is not None and any(M.sides(x)[0] == l and M.sides(x)[1] == "<=" and num(M.sides(x)[2]) is not None and num(M.sides(x)[2]) <= num(r) for x in k)
for name, good, taken, fails, complete in X.X + later.X:
    t = X.bad((name, good, taken)); D = M.remaining(cc, t); bad = []; n += 1; d = {}
    if D["accepted"] or D["exit"] == 0: bad.append(("lie", "told as accepted"))
    if len(D["failures"]) != len(fails) or D["complete"] != complete: bad.append(("count", len(D["failures"]), D["complete"]))
    for f, (fn, where, whose, callers, true, false) in zip(D["failures"], fails):
        bad += [("lie", c, f["known"]) for c in false if holds(f, c)] + [("missed", c, f["known"]) for c in true if not holds(f, c)]; b = f["breaks"]
        if (f["function"], b["where"], b["whose"]) != (fn, where, whose): bad.append(("place", f["function"], b))
        if {g: ok for g, _, ok in b.get("callers", [])} != callers: bad.append(("callers", b.get("callers")))
    for b in bad: T[b[0]] += 1; print(name, b)
    if v: print("--", name, D["checks"], [(f["known"], f["breaks"]["where"]) for f in D["failures"]])
for name, t, ok in later.F:
    n += 1; D = M.remaining(cc, t, tool=os.path.join(os.path.dirname(os.path.abspath(__file__)), "../b/assurance.py"))
    if D["accepted"] or not D["complete"] or not ok(D): T["more"] += 1; print(name, D["failures"])
print(n, "examples", T)
