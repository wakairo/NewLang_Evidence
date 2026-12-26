"""owner.py COMPILER: damage one duty of the owner in every form; nothing may be accepted.
Also returns from inside the loan, and what the code after a join may believe."""
import collections, subprocess, sys, tempfile, re
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from forms import *
cc = sys.argv[1]; T = Path(tempfile.mkdtemp()); X = []
EM = "fn main() -> unit { unit }\n"; REL = "release_heap(h); "
def places(b, w):
    i = b.find(w)
    while i >= 0: yield i; i = b.find(w, i + 1)
for c in cells():
    res, target, shape, w = c; own = res in OWN or target == "own"
    if not own: continue
    b = body(*c); main = program(*c)[len(DECL) + len(b):]; n = 0
    for i in places(b, REL):
        X.append((c, "forget", DECL + b[:i] + b[i + len(REL):], main)); X.append((c, "twice", DECL + b[:i] + REL + b[i:], main))
    for word in ("(h)", "return h;", "break h;", " h }"):
        for i in places(b, word):
            at = max(b.rfind(";", 0, i), b.rfind("{", 0, i)) + 1
            if res in OWN and "loan_write" not in b[at:i + 1] and "release" not in b[at:i + 1] and "inner(" not in b[at:i+1] and "find(" not in b[at:i+1]:
                X.append((c, "released", DECL + b[:at] + " " + REL + b[at:], main))
                if shape != "flag" or i < b.rfind("let hit"): pass
    for i in places(b, "continue("): X.append((c, "next", DECL + b[:i] + REL + b[i:], main))
    if target == "own":
        for i in places(b, "loan_write(h)"): X.append((c, "write-after", DECL + b[:i] + REL + b[i:], main))
def one(x):
    c, k, s, m = x; o = []
    for t in (m, EM):
        p = T / f"{abs(hash((x, t)))}.nl"; p.write_text(s + t); q = subprocess.run([cc, "--check", str(p)], capture_output=True, text=True)
        z = re.search(r"\[([A-Z0-9-]+)\]", q.stderr); o.append("ok" if not q.returncode else z.group(1))
        if q.returncode: p.unlink()
    return c, k, o
with ThreadPoolExecutor(4) as e: R = list(e.map(one, X))
print(len(R), collections.Counter((k, *sorted(set(o))) for _, k, o in R))
print("ACCEPTED", [(c, k, o) for c, k, o in R if "ok" in o][:8]); print(T)
