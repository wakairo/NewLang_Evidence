#!/usr/bin/env python3
"""Breaks ledger.py in one place at a time; small.py has to notice. usage: mutants.py [PATTERN OF NAMES]"""
import os, re, subprocess, sys, tempfile
H = os.path.dirname(os.path.abspath(__file__)); src = open(H + "/ledger.py").read(); M = [
 ("another program is not noticed", 'if sha(source) != R["source"]:', "if False:"),
 ("other evidence is not noticed", "    if other: return", "    if False: return"),
 ("an assumption without a meaning passes", 'bad.append(("not known", f"{c}: nobody wrote what this means: {x}")); continue', "continue"),
 ("a property that is not there passes", "or unknown: bad", ": bad"),
 ("circles at the same point pass", "if n in reach(n, set()):", "if False:"),
 ("earlier is not told apart", "if not earlier and q not in seen", "if q not in seen"),
 ("what it leans on is not looked at", 'if b == "holds": continue', "continue"),
 ("only the first step of a chain", "    while moved:\n", "    for _ in [0]:\n"),
 ("an assertion that nobody comes to counts", 'if a["holds"] and a["text"] not in come]', "if False]"),
 ("a check that comes to nothing counts", '* (not K["comes_to_something"])', "* 0"),
 ("a loop that was cut short counts", 'any("unwinding assertion" in a["text"] and not a["holds"]', 'any(False and not a["holds"]'),
 ("loops may be cut without a word", 'cut = [f"loops end after {unwind} rounds"] if cut_short else []', "cut = []"),
 ("a check that was left out", 'for c in by for x in G.get("needs", [])', "for c in by for x in []"),
 ("a check that was taken out", 'and "disable" in l', "and False"),
 ("quiet ends", 'if c in ("abort", "exit", "_Exit", "quick_exit")', "if False"),
 ("no input is open", 'else ["no input is left open"]', "else []"),
 ("memory", 'else []\n        C[name]', 'and False else []\n        C[name]'),
 ("functions that nobody looks at", "rest = [f for f in R[\"program\"] if", "rest = [f for f in [] if"),
 ("no body", "no_body=sorted(no_body | ", "no_body=sorted(set() | "),
 ("a check that did not run", 'if not K or not K["ended"]: bad.append', 'if not K or not K["ended"]: [].append'),
 ("two assumptions in a line are one", "if len(found) == of: return found[nth]", "if found: return found[0]"),
 ("a check that is not named", 'bad += [("not known", f"{c} speaks of', 'bad += 0 * [("not known", f"{c} speaks of'),
 ("red is green", '[("broken" if a["ended"]', '[("holds" if a["ended"]'),
 ("an assertion that says that nobody comes here", 'if (f, l) in never_true: return', 'if False: return'),
 ("an assertion that is not there", "* (not mine and by", "* (False and by")]
missed = 0
for name, a, b in [("as it is", "", "")] + [m for m in M if len(sys.argv) < 2 or re.search(sys.argv[1], m[0])]:
    assert not a or src.count(a) == 1, (name, src.count(a)); p = tempfile.mkdtemp() + "/ledger.py"; open(p, "w").write(src.replace(a, b) if a else src)
    r = subprocess.run([sys.executable, "-B", H + "/small.py", p], capture_output=True, text=True); last = (r.stdout.strip() or "crash " + r.stderr[-90:]).splitlines()[-1]; good = ("wrong: 0 told" in last) == (not a); missed += not good; print("ok  " if good else "MISS", name, "|", last, flush=True)
print(len(M), "mutants, wrong:", missed)
