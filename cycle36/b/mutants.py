#!/usr/bin/env python3
"""Breaks assurance.py in one way each time and tells whether check.py sees it. usage: mutants.py NEWLANGC OUTDIR FILE.nl..."""
import os, shutil, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__)); cc, out = sys.argv[1:3]
M = {"all locals look alike": ('number.setdefault(x, len(number))', '0'),
 "a summary keeps the names, and the signature is left out": ('return sha([s.canon(n, end), s.type_text(w[:end]), t]), "summary"', 'return sha({k: v for k, v in s.summary[n].items() if k != "function"}), "summary"'),
 "what runs before is left out": ('sorted({s.deep(g) for g in s.run[n]})', '[s.deep(n)]'),
 "entries that C connects are apart": ('x | C if x & C or any(s.f[c]["foreign"] for c in x) else x', 'x'),
 "asserts of the run are not awaited under assume": ('or contracts == "check" else sorted(x for c in u.run[n] for x', 'or True else sorted(x for c in u.run[n] for x'),
 "the functions and premises that a row goes by are not compared": (' and by(r, o)', ''),
 "a word with a second meaning counts as a local": (' - {w for b, w in d["tokens"] if b not in here} - fixed', ''),
 "the text of a proof is not compared": ('"rb").read()) == f["sha256"]', '"rb").read()) != ""'),
 "what is called is left out": ('name=lambda c: ["calls", s.deep(c)]), s.type_text', 'name=lambda c: "calls"), s.type_text'),
 "the types are left out": ('return sorted([s.kind[t], [s.kind[w]', 'return sorted([0, [0'),
 "the setting and the compiler are left out": ('world = [compiler, contracts, also]', 'world = []'),
 "a premise that expired does not count": ('if bad: r["waits_for"]', 'if False: r["waits_for"]'),
 "types of one shape are one": ('if seen.count(x) == 1 and not', 'if not'),
 "assert: the functions above are left out": ('sorted(sha(nameless(g)) for g in chain)', '[]'),
 "assert: what its value is made of is left out": ('sorted(s.deep(b) for b in bodies)]), dict', '0]), dict'),
 "assert: a call that may not come back does not count": ('if at < last and c not in chain and s.stops(c)]', 'if False]'),
 "assert: conditions do not count": ('[(g, r) for r in conditions if r[0] < last] +', ''),
 "assert: the arguments above are not followed": ('todo += [(h, args[p])', 'todo += [(h, args[p]) for _ in ()'),
 "assert: a local that is lent keeps its value": ('if x.startswith("loan_") and after == "("', 'if False'),
 "assert: where a local comes from is not followed": ('todo += [(g, y) for y in source.get(x, [])]', 'pass'),
 "assert: what C keeps does not count": ('if any(s.f[y]["foreign"] for x in bodies for y in (x, *s.down[x])):', 'if False:'),
 "assert: a function runs once": ('again |= len(ways) > len(set(ways))', 'again |= False'),
 "assert: memory does not count": ('if any(not s.values(b) for b in bodies): return None', ''),
 "assert: whether C calls an entry does not count": ('given = {g for g in chain if s.f[g]["exported"]}', 'given = set()'),
 "meaning: who puts something in does not count": ('if a[h] != b[h]} |', 'if False} |'),
 "meaning: a proof does not see it": (', sorted([R["types"][t], sorted(R["means"][t].values())] for t in r.get("looks_into", []))])', '])'),
 "meaning: who hands something down does not count": ('if into[n].get(t) for c in u.run[n]}', 'if into[n].get(t) for c in [n]}'),
 "meaning: what C keeps does not count": ('if into[n].get(t) for c in u.run[n]}', 'if into[n].get(t) for c in (n, *u.up[n])}'),
 "meaning: who is gone does not count": ('if a[h] != b[h] and n not in N["means"][t]}', 'if False}'),
 "meaning: what is looked into below does not count": ('for c in (r["function"], *u.down[r["function"]]) for t in into[c]', 'for t in into[r["function"]]'),
 "meaning: a promise of C does not count": ('if u.f[c]["foreign"] or c == n and u.f[c]["exported"])', 'if False)'),
 "a promise of a single function is for nobody": ('sorted([x, P[x]] for x in names)', '0'),
 "the other lines of a contract do not count": ('[bool(files), P[""],', '[bool(files),')}
for k, (a, b) in M.items():
    d = f"{out}/mutant"; shutil.rmtree(d, ignore_errors=True); os.makedirs(d); s = open(f"{here}/assurance.py").read(); assert s.count(a) == 1, k
    open(f"{d}/assurance.py", "w").write(s.replace(a, b))
    for f in ("check.py", "check_text.py", "fixed.py", "runs.py"): shutil.copy(f"{here}/{f}", d)
    r = subprocess.run([sys.executable, f"{d}/check.py", cc, f"{d}/o", "3", "12", *sys.argv[3:]], capture_output=True, text=True); q = subprocess.run([sys.executable, f"{d}/fixed.py", cc, f"{d}/p"], capture_output=True, text=True)
    z = subprocess.run([sys.executable, f"{d}/runs.py", cc, f"{d}/q", "21", "90", "12"], capture_output=True, text=True); z = next((l for l in z.stdout.splitlines() if l.startswith("FALSE")), "runs.py broke: " + z.stderr[-200:])
    n = next((l for l in r.stdout.splitlines() if l.startswith("FALSE")), "check.py broke: " + r.stderr[-200:]); bad = [l for l in q.stdout.splitlines() if l.startswith("BAD")]
    print(("seen    " if n.split()[-1] != "0" or z.split()[-1] != "0" or bad else "NOT SEEN"), k, "|", n, "| runs:", z, "| fixed:", len(bad))
