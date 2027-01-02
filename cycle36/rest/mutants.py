#!/usr/bin/env python3
"""Breaks remaining.py in one place at a time; judge.py or truth.py has to notice. usage: mutants.py NEWLANGC"""
import concurrent.futures, os, re, subprocess, sys, tempfile
H = os.path.dirname(os.path.abspath(__file__)); src = open(H + "/remaining.py").read(); M = [
 ("a function of one's own is taken for an operation of its name", "(x in s.f or x not in (", "(False or x not in ("),
 ("the question is put after what is taken as given", "return asked(s, [(where, where, first + TRY.format(condition))] + edits) ", "return asked(s, edits + [(where, where, first + TRY.format(condition))]) "),
 ("a question that does not fit counts as proved", 'endswith("let z_try = u8(1) ") else None', 'endswith("let z_try = u8(1) ") else True'),
 ("a bound one too low", 'up = a; a, b = lo, hi', "up = max(lo, a - 1); a, b = lo, hi"),
 ("the lower bound one too high", 'if up == a: out.append', "a = min(hi, a + (a != lo)); \n        if up == a: out.append"),
 ("the callers the other way round", 'out["callers"].append([g, s.at(s.w[j][0]), ok])', 'out["callers"].append([g, s.at(s.w[j][0]), None if ok is None else not ok])'),
 ("the callers not asked", "if here and len(args) >= len(P):", "if False:"),
 ("what is read from memory is taken as the same everywhere", 'if x in lent or x in ("loop", "match", "let", "|", "=", "@"): return False', "return True"),
 ("what stands behind the operation is not looked at", "while i < z and i + 1", "while i < o and i + 1"),
 ("a call around the operation is every call", "and i < o < s.close[i + 1]: i += 1; continue", ": i += 1; continue"),
 ("a name lives on after its block", 'for a, b in s.close.items() if w[a][1] == "{"): continue', 'for a, b in s.close.items() if False): continue'),
 ("no statement writes", "if s.w[i + 1][1] == \"(\" and is_name(x) and x not in (\"read", "if False and x not in (\"read"),
 ("a callee's condition on memory is asked in the caller", 'here = all(s.stable(f["function"], x) for x in c1) and all(', "here = all("),
 ("in an arm memory is taken as after it", 'and s.stable(f["function"], c)):', "):"),
 ("callers are asked before the statement", "ok = asked(s, given + E)", "ok = None; args = ['u8(0)'] * 0 + args; s.stable = lambda *a: True"),
 ("who waits is found by the text", 'q = start_of(f["edits"][0])', 'q = text.index(f["edits"][0][2])'),
 ("only the first condition is named", "known_if=list(range(1, len(F) + 1))", "known_if=list(range(1, n + 1))"),
 ("stops after the first", "len(F) == 20", "len(F) == 1"),
 ("the conditions of both arms hold", 'C.append("!{ " + c + " }")', "C.append(c)"),
 ("the facts of the arms are not asked", "if ask(c)]\n", "]\n"),
 ("a loop is not seen", 'return "loop", j', 'pass'),
 ("the exit status is that of the copy", "exit=r[7]", "exit=0"),
 ("the name of an arm is not seen", 'if has(a, j) and i <', 'if False and i <'),
 ("what a let takes apart is not seen", '("let" if w[j + 1][1] == name else "pattern"), j', '("let", j) if w[j + 1][1] == name else ("parameter", -1)'),
 ("an arm is asked though a name means something else there", 'if need and here(a)', 'if need'),
 ("an arm is asked for the first condition only", '"z_v", " && ".join(need)); ok', '"z_v", need[0] if need else ""); ok'),
 ("the same words are taken twice", "twice and new == swap[0][0] and s.w[i][0] > r[0]", "0"),
 ("complete though it stopped", "complete=last is None", "complete=True")]
def run(p, *a): r = subprocess.run([sys.executable, "-B", *a], capture_output=True, text=True, env={**os.environ, "REMAINING": p}); return r.stdout.strip().splitlines()[-1] if r.stdout.strip() else "crash " + r.stderr[-80:]
ok = lambda j, t: bool(re.search(r"'lie': 0, 'missed': 0, 'place': 0, 'callers': 0, 'count': 0, 'more': 0", j)) and "'FACTS': 0, 'ARMS': 0, 'CALLERS': 0" in t
cc = os.path.abspath(sys.argv[1]); missed = 0
def one(m):
    name, a, b = m; assert not a or src.count(a) == 1, (name, src.count(a)); d = tempfile.mkdtemp(); p = d + "/remaining.py"; open(p, "w").write(src.replace(a, b) if a else src)
    j, t = run(p, H + "/judge.py", cc, p), run(p, H + "/truth.py", cc, "1", "60"); return name, ok(j, t) == (not a), j, t
with concurrent.futures.ThreadPoolExecutor(4) as E:
    for name, good, j, t in E.map(one, [("as it is", "", "")] + [m for m in M if len(sys.argv) < 3 or re.search(sys.argv[2], m[0])]): missed += not good; print("ok  " if good else "MISS", name, "|", j, "|", t, flush=True)
print(len(M), "mutants, wrong:", missed)
