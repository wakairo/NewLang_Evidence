#!/usr/bin/env python3
"""Checks --c-map: the C is the same with and without it, every local is declared at the told place under the told name, every
piece of C lies in its function, and the told name stands in the source of that function. usage: cmap.py NEWLANGC OUTDIR FILE.nl..."""
import collections, json, os, re, subprocess, sys
import check_text as T
cc, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True); n = collections.Counter(); bad = []
for f in sys.argv[3:]:
    run = lambda name, *o: subprocess.run([cc, "--emit-c-library", f"{out}/{name}", f, *o], capture_output=True, text=True)
    for x in ("a.c", "b.c", "b_map.jsonl"):
        if os.path.exists(f"{out}/{x}"): os.remove(f"{out}/{x}")
    a, b = run("a"), run("b", "--c-map"); n["programs"] += 1
    if (a.returncode, a.stderr.replace(f"{out}/a", "")) != (b.returncode, b.stderr.replace(f"{out}/b", "")): bad.append((f, "another verdict", b.stderr[:200])); continue
    if a.returncode: n["no C"] += 1; continue
    A, B = (open(f"{out}/{x}.c").read() for x in "ab"); src = open(f, "rb").read().decode(errors="replace"); F = T.functions(src)
    if A.replace('"a.h"', '"b.h"') != B: bad.append((f, "another C"))
    n["with C"] += 1; here = None; called = collections.Counter()
    for m in map(json.loads, open(f"{out}/b_map.jsonl")):
        if "function" in m: here = m; called[m["c_name"]] += 1; n["functions"] += 1; i, j, k = F[m["function"]]
        elif "local" in m:
            n["locals"] += 1; text = B[m["at"]:].lstrip(); head = re.split(r"[=;,){]", text, maxsplit=1)[0]
            if not re.search(r"\b%s$" % m["c_name"], head.strip()): bad.append((f, "not declared there", m, text[:80]))
            if m["local"] is None: n["values without a name"] += 1
            elif not re.search(r"\b%s\b" % re.escape(m["local"]), src[i:k]): bad.append((f, "no such word", m))
        elif "c" in m:
            n["pieces"] += 1
            if not (i <= m["source"][0] <= m["source"][1] <= k): bad.append((f, "outside its function", here, m))
    wanted = set(re.findall(r"^static [^;\n]*\b(nl_fn_\d+(?:_\d+)?)\([^;]*\)\n\{", B, re.M))
    if wanted - set(called): bad.append((f, "functions without a source", wanted - set(called)))
print(dict(n)); print("WRONG", len(bad)); [print("  ", *x) for x in bad[:12]]
