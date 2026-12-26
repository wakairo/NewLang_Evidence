"""Do two compilers answer the same for every .nl of a checkout? (#2531)
usage: unchanged.py OLD NEW CHECKOUT
--check, C to stdout, --emit-c17-to and --emit-c-library: exit code, both streams, and every file."""
import os, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
HASH = re.compile(rb"sha256:[0-9a-f]{64}")     # of the sources of the compiler, in a generated file
old, new, root = sys.argv[1:]
files = subprocess.run(["git", "-C", root, "ls-files", "*.nl"], capture_output=True, text=True).stdout.split()
def answer(nl, f):
    out = []
    for mode in (["--check"], [], ["--emit-c17-to"], ["--emit-c-library"]):
        with tempfile.TemporaryDirectory() as d:
            to = [os.path.join(d, "x.c" if mode[0] == "--emit-c17-to" else "x")] if mode and mode[0] != "--check" else []
            p = subprocess.run([nl, *mode, *to, f], capture_output=True, cwd=root)
            out.append((p.returncode, p.stdout.replace(d.encode(), b"D"), p.stderr.replace(d.encode(), b"D"),
                        sorted((n, HASH.sub(b"H", open(os.path.join(d, n), "rb").read().replace(d.encode(), b"D"))) for n in os.listdir(d))))
    return out
def one(f):
    a, b = answer(old, f), answer(new, f)
    return f, a == b, tuple((x[0], len(x[3])) for x in a)
from collections import Counter
with ThreadPoolExecutor(4) as e: R = list(e.map(one, files))
D = [r[0] for r in R if not r[1]]
print(len(R), "files,", len(D), "changed", D[:20])
for i, m in enumerate(("--check", "C to stdout", "--emit-c17-to", "--emit-c-library")):
    print(m, "(exit, files written):", dict(Counter(r[2][i] for r in R)))
