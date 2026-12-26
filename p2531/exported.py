"""The same comparison with every function that C can call exported (#2531).
usage: exported.py OLD NEW CHECKOUT EXPORTSWEEP     (EXPORTSWEEP: p2514/exportsweep.py)
exit code, both streams, NAME.c and NAME.h."""
import os, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
old, new, root, tool = sys.argv[1:]
scope = {"__name__": "x"}
sys.argv = ["", old, root]
exec(open(tool).read().split("def r(*a)")[0], scope)
def one(f):
    t, n = scope["export"](open(os.path.join(root, f), errors="replace").read())
    if not n: return None
    out = []
    for nl in (old, new):
        with tempfile.TemporaryDirectory() as d:
            open(d + "/x.nl", "w").write(t)
            p = subprocess.run([nl, "--emit-c-library", "y", "x.nl"], capture_output=True, cwd=d)
            out.append((p.returncode, p.stdout, p.stderr, sorted((k, re.sub(rb"sha256:[0-9a-f]{64}", b"H", open(d + "/" + k, "rb").read())) for k in os.listdir(d))))
    return f, n, out[0] == out[1], out[0][0]
with ThreadPoolExecutor(4) as e: R = [x for x in e.map(one, scope["F"]) if x]
D = [r[0] for r in R if not r[2]]
print(len(R), "files with", sum(r[1] for r in R), "exported functions,", sum(r[3] == 0 for r in R), "make a library,", len(D), "changed", D[:9])
