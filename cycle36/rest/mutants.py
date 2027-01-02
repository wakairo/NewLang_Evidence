#!/usr/bin/env python3
"""Breaks remaining.py in one place at a time; judge.py or truth.py has to notice. usage: mutants.py NEWLANGC"""
import os, re, subprocess, sys, tempfile
H = os.path.dirname(os.path.abspath(__file__)); src = open(H + "/remaining.py").read(); M = [
 ("the question is put after what is taken as given", "E = [(where, where, first + TRY.format(condition))] + edits ", "E = edits + [(where, where, first + TRY.format(condition))] "),
 ("a question that does not fit counts as proved", 'endswith("let z_try = u8(1) ") else None', 'endswith("let z_try = u8(1) ") else True'),
 ("a bound one too low", "if a < b:" if "if a < b:" in src else 'up = a; a, b = lo, hi', "up = max(lo, a - 1); a, b = lo, hi"),
 ("the lower bound one too high", 'if up == a: out.append', "a = min(hi, a + (a != lo)); \n        if up == a: out.append"),
 ("the callers the other way round", 'out["callers"].append([g, s.at(s.w[j][0]), ok])', 'out["callers"].append([g, s.at(s.w[j][0]), None if ok is None else not ok])'),
 ("the callers not asked", "if here and len(args) >= len(P):", "if False:"),
 ("stops after the first", "len(F) == 20", "len(F) == 1"),
 ("the conditions of both arms hold", 'C.append("!{ " + c + " }")', "C.append(c)"),
 ("the facts of the arms are not asked", "if ask(c)]\n", "]\n"),
 ("a loop is not seen", 'if x == "loop" and w[j + 1][1] == "("', 'if x == "loo" and w[j + 1][1] == "("'),
 ("the exit status is that of the copy", "exit=r[7]", "exit=0"),
 ("complete though it stopped", "complete=last is None", "complete=True")]
def run(p, *a): r = subprocess.run([sys.executable, "-B", *a], capture_output=True, text=True, env={**os.environ, "REMAINING": p}); return r.stdout.strip().splitlines()[-1] if r.stdout.strip() else "crash " + r.stderr[-80:]
ok = lambda j, t: bool(re.search(r"'lie': 0, 'missed': 0, 'place': 0, 'callers': 0, 'count': 0", j)) and "'LIES': 0" in t
cc = os.path.abspath(sys.argv[1]); missed = 0
for name, a, b in [("as it is", "", "")] + [m for m in M if len(sys.argv) < 3 or sys.argv[2] in m[0]]:
    assert not a or src.count(a) == 1, (name, src.count(a)); d = tempfile.mkdtemp(); p = d + "/remaining.py"; open(p, "w").write(src.replace(a, b) if a else src)
    j, t = run(p, H + "/judge.py", cc, p), run(p, H + "/truth.py", cc, "1", "60"); good = ok(j, t) == (not a); missed += not good; print("ok  " if good else "MISS", name, "|", j, "|", t)
print(len(M), "mutants, wrong:", missed)
