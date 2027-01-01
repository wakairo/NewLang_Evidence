#!/usr/bin/env python3
"""Breaks assurance.py in one way each time and tells whether check.py sees it. usage: mutants.py NEWLANGC OUTDIR FILE.nl..."""
import os, shutil, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__)); cc, out = sys.argv[1:3]
M = {"all locals look alike": ('number.setdefault(x, len(number))', '0'),
 "a summary keeps the names, and the signature is left out": ('return sha([s.canon(n, end), s.type_text(w[:end]), t]), "summary"', 'return sha({k: v for k, v in s.summary[n].items() if k != "function"}), "summary"'),
 # Not seen, and nothing can show it: a caller of such a function is decided by bodies, and then no summary is used at all.
 "a summary that no call can use is used": ('if not m or m["unused"] or not m["collected"] or not m["effects_known"] or not m.get("relations_known", True): return None', 'if not m: return None'),
 "a definition decided by bodies goes by the summaries": ('not in ("summaries", "no calls")', 'not in ("summaries", "no calls", "bodies")'),
 "what runs before is left out": ('sorted({s.deep(g) for g in s.run[n]})', '[s.deep(n)]'),
 "entries that C connects are apart": ('x | C if x & C or any(s.f[c]["foreign"] for c in x) else x', 'x'),
 "asserts that run before are no premises under assume": ('(u.run[n] if contracts == "assume" else below)', 'below'),
 "the functions and premises that a row goes by are not compared": (' and by(r, o)', ''),
 "a word with a second meaning counts as a local": (' - {w for b, w in d["tokens"] if b not in here} - fixed', ''),
 "the text of a proof is not compared": ('"rb").read()) == f["sha256"]', '"rb").read()) != ""'),
 "what is called is left out": ('name=lambda c: ["calls", s.deep(c)]), s.type_text', 'name=lambda c: "calls"), s.type_text'),
 "the types are left out": ('return sorted(out.items())', 'return sorted((t, []) for t in out)'),
 "the setting and the compiler are left out": ('world = [compiler, contracts, also]', 'world = []'),
 "a premise that expired does not count": ('if bad: r["waits_for"]', 'if False: r["waits_for"]')}
for k, (a, b) in M.items():
    d = f"{out}/mutant"; shutil.rmtree(d, ignore_errors=True); os.makedirs(d); s = open(f"{here}/assurance.py").read(); assert s.count(a) == 1, k
    open(f"{d}/assurance.py", "w").write(s.replace(a, b))
    for f in ("check.py", "check_text.py", "fixed.py"): shutil.copy(f"{here}/{f}", d)
    r = subprocess.run([sys.executable, f"{d}/check.py", cc, f"{d}/o", "3", "12", *sys.argv[3:]], capture_output=True, text=True); q = subprocess.run([sys.executable, f"{d}/fixed.py", cc, f"{d}/p"], capture_output=True, text=True)
    n = next((l for l in r.stdout.splitlines() if l.startswith("FALSE")), "check.py broke: " + r.stderr[-200:]); bad = [l for l in q.stdout.splitlines() if l.startswith("BAD")]
    print(("seen    " if n.split()[-1] != "0" or bad else "NOT SEEN"), k, "|", n, "| fixed:", len(bad))
