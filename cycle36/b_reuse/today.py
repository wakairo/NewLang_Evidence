#!/usr/bin/env python3
"""Asks the tool of today (../../cycle35/b/assurance.py) the questions of cases.py. usage: today.py NEWLANGC ASSURANCE.py [more] [--cases2] > ANSWERS"""
import json, os, subprocess, sys, tempfile
import cases as X
if "--cases2" in sys.argv: sys.argv.remove("--cases2"); import cases2
cc, tool = map(os.path.abspath, sys.argv[1:3]); d = tempfile.mkdtemp()
def run(*a): return json.loads(subprocess.run([sys.executable, "-B", tool, *a], cwd=d, capture_output=True, text=True, check=True).stdout)
SAY = {"continues": X.K, "reestablished": X.R, "expired": X.R, "unknown": X.U, "same behaviour": "same behaviour"}; J = {}
for n, (a, b, x, y, mode, _) in X.PAIRS.items():
    for name, t in (("a.nl", a), ("b.nl", b), ("a.h", x), ("b.h", y)): open(f"{d}/{name}", "w").write(t or "")
    with_ = lambda h: ["--contracts", mode] + (["--contract", h] if x else [])
    # both files have the same name for the tool, as they have for a user
    os.makedirs(f"{d}/o", exist_ok=True); os.makedirs(f"{d}/n", exist_ok=True); os.replace(f"{d}/a.h", f"{d}/o/p.h"); os.replace(f"{d}/b.h", f"{d}/n/p.h")
    old = run("record", cc, "a.nl", *with_("o/p.h")); json.dump(old, open(f"{d}/old.json", "w")); J[n] = run("diff", "old.json", cc, "b.nl", "--json", *with_("n/p.h"))["rows"]
for c, q, e, _, _ in X.ROWS:
    f, what = q.split("/"); g = "cannot ask"
    if e in ("", X.NO):                                             # it takes nothing that was shown elsewhere of a new version
        R = [SAY[r["after"]] for r in J[c] if r["function"] == f and (r["ground"] == "static" if what == "safe" else r["operation"] == "assert" if what == "assert" else r["guarantee"] == "answer")]
        assert R, (c, q); g = X.R if X.R in R else X.U if X.U in R else "same behaviour" if "same behaviour" in R else X.K
    print(c, q + (" | " + e if e else ""), g, sep="\t")
for c, _, _, q, _, _ in X.ASKS: print(c, q, "cannot ask", sep="\t")      # it has no way to ask for an effect
if len(sys.argv) > 3:                                               # and what it says where it cannot be given what was shown
    for c in ("A3", "A4"): print(c, sorted({(r["function"], r["after"]) for r in J[c] if r["guarantee"] == "answer"}), file=sys.stderr)
    for c, f in (("A1", "put2"), ("A2", "put2"), ("A3", "same_size"), ("B1", "next"), ("B5", "next")): print(c, f, sorted({(r["after"], "; ".join(r["because"]), r["own"], *r.get("waits_for", [])) for r in J[c] if r["function"] == f and r["ground"] == "static"}), file=sys.stderr)
