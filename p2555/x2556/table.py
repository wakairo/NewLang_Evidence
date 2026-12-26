"""table.py COMPILER [--run] [filter]: verdict of every form; --run also builds and runs it."""
import collections, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from forms import *
cc = sys.argv[1]; go = "--run" in sys.argv; flt = [a for a in sys.argv[2:] if a[0] != "-"]
T = Path(tempfile.mkdtemp())
def one(c):
    f = T / ("-".join(map(str, c[:3])) + "".join(map(str, c[3]))); p = f.with_suffix(".nl"); p.write_text(program(*c))
    q = subprocess.run([cc, *([] if go else ["--check"]), str(p)], capture_output=True, text=True)
    if q.returncode: m = re.search(r":(\d+):.*\[([A-Z0-9-]+)\]", q.stderr); return c, (m.group(2) + ("" if int(m.group(1)) in (10, 11) else "@" + m.group(1)) if m else q.stderr[:90])
    if not go: return c, "ok"
    g = f.with_suffix(".c"); g.write_text(q.stdout); x = f.with_suffix(".x")
    k = subprocess.run(["gcc-14", "-std=c17", "-O1", "-fsanitize=address,undefined", "-fno-sanitize-recover=all", str(g), "-o", str(x)], capture_output=True, text=True)
    if k.returncode: return c, "CC"
    r = subprocess.run([str(x)], capture_output=True, text=True); x.unlink(); return c, "ok" if not r.returncode else "RUN" + r.stderr[:60]
C = [c for c in cells() if all(x in c for x in flt)]
with ThreadPoolExecutor(4) as e: R = dict(e.map(one, C))
n = collections.Counter(R.values()); print(len(C), dict(n))
g = collections.defaultdict(collections.Counter)
for (res, t, s, w), v in R.items():
    if v != "ok": g[(s, t, v)][res] += 1
for k, v in sorted(g.items()): print(*k, dict(v))
import json; json.dump([[*map(str, k), v] for k, v in R.items()], open("last.json", "w"))
