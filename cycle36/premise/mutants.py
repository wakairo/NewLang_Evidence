#!/usr/bin/env python3
"""Breaks ledger.py in one place at a time; small.py has to notice. usage: mutants.py [PATTERN OF NAMES]"""
import concurrent.futures, os, re, subprocess, sys, tempfile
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
 ("quiet ends", 'if c in ("abort", "exit", "_Exit", "quick_exit")})', "if False})"),
 ("no input is open", 'else ["no input is left open"]', "else []"),
 ("memory", 'else []\n        C[name]', 'and False else []\n        C[name]'),
 ("functions that nobody looks at", "rest = [f for f in R[\"program\"] if", "rest = [f for f in [] if"),
 ("no body", "no_body=sorted(no_body | ", "no_body=sorted(set() | "),
 ("a check that did not run", 'if not K or not K["ended"]: bad.append', 'if not K or not K["ended"]: [].append'),
 ("two assumptions in a line are one", "if len(found) == of: return found[nth]", "if found: return found[0]"),
 ("a check that is not named", 'bad += [("not known", f"{c} speaks of', 'bad += 0 * [("not known", f"{c} speaks of'),
 ("red is green", '[("broken" if a["ended"]', '[("holds" if a["ended"]'),
 ("an assertion that says that nobody comes here", 'if (f, l) in never_true: return', 'if False: return'),
 ("an assertion that is not there", "* (not mine and by", "* (False and by"),
 ("an argument that is not known passes", "elif args[i] not in PLAIN: out.append(args[i])", "elif False: pass"),
 ("what is looked at only if", "for f, e in looks(F, program).items():", "for f, e in ():"),
 ("only what stands behind the other way is seen", "if d != e or a != c:", "if d != e:"),
 ("a call of the program is not a look", "or any(c in program or E.get(c) for c in", "or any(False for c in"),
 ("rounds without an end", "for f in mine if stuck(F, f)", "for f in mine if False"),
 ("an input that is narrowed", "for x in narrowed(F[f])", "for x in []"),
 ("a place in a table is taken for a sum", 'r"^ASSIGN .*? := |', 'r"^ASSIGN \\S+ := |'),
 ("types and first values", "if n in now and now[n] != x", "if False"),
 ("first values", 'm[3].strip() if "static_lifetime" in m[4]', '"" if "static_lifetime" in m[4]'),
 ("two checks of a name are one", 'names[n] = x if used[x] == 1 else f"{x} #{used[x]}"', "names[n] = x"),
 ("a name that is used twice passes", '* (c in R["same_name"])', "* 0"),
 ("calloc and realloc", 'in ("malloc", "calloc", "realloc", "aligned_alloc")', 'in ("malloc",)'),
 ("quiet ends of the harness", 'for f, b in F.items() if f not in LIBRARY and not f.startswith("__CPROVER") for c in calls(b) if c in ("abort"', 'for f, b in F.items() if f in base for c in calls(b) if c in ("abort"'),
 ("a file that changed since", '    if moved: return', '    if False: return'),
 ("a header that lies further away", "if below.get(f) == sha(f) or", "if False or"),
 ("a part counts as the whole", 'bad.append(("partly", m["limits"]))', "pass"),
 ("what leans on a part is shown", '"not known" if b == "partly" else b', '"holds" if b == "partly" else b'),
 ("one proof speaks for all", 'def best(n): return "broken" if now[n][0] == "broken" else min(now[n], key=LAST.index)', "def best(n): return now[n][0]"),
 ("a counterexample is hidden by another proof", 'return "broken" if now[n][0] == "broken" else min(', "return min("),
 ("success and failure together are not told", 'if state == "broken" and any(q["state"] == "holds" for q in Q):', "if False:")]
missed = 0
def one(m):
    name, a, b = m; assert not a or src.count(a) == 1, (name, src.count(a)); p = tempfile.mkdtemp() + "/ledger.py"; open(p, "w").write(src.replace(a, b) if a else src)
    r = subprocess.run([sys.executable, "-B", H + "/small.py", p], capture_output=True, text=True); last = (r.stdout.strip() or "crash " + r.stderr[-90:]).splitlines()[-1]; return name, ("wrong: 0 told" in last) == (not a), last
J = [("as it is", "", "")] + [m for m in M if len(sys.argv) < 2 or re.search(sys.argv[1], m[0])]
with concurrent.futures.ThreadPoolExecutor(2) as E:
    for name, good, last in E.map(one, J): missed += not good; print("ok  " if good else "MISS", name, "|", last, flush=True)
print(len(J) - 1, "mutants, wrong:", missed)
