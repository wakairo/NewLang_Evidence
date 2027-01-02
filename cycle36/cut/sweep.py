"""sweep.py NEWLANGC DIR [OUT.json]: every refused .nl under DIR, cut or not and why."""
import collections, glob, json, sys
from concurrent.futures import ThreadPoolExecutor
import cut
cc, where = sys.argv[1:3]
def one(f):
    t = open(f, errors="replace").read()
    if not t.isascii(): t = t.encode("ascii", "replace").decode()
    r = cut.compile_(cc, t)
    if r is None: return f, "accepted", "", 0, 0
    if not cut.STATE.search(r[1]): return f, "no runs to speak of", r[1], 0, 0
    _, stops, why = cut.cut(cc, t)
    return f, "cut" if why is None else "not cut", r[1] if why is None else f"{r[1]} then {why.split(' ', 1)[-1]}", len(stops), sum(1 for s in stops if s[1])
files = sorted(glob.glob(where + "/**/*.nl", recursive=True))
with ThreadPoolExecutor(4) as e: R = list(e.map(one, files))
n = collections.Counter(r[1] for r in R); print(dict(n))
print("stops with a condition", sum(r[4] for r in R if r[1] == "cut"), "of", sum(r[3] for r in R if r[1] == "cut"), "; copies with one stop", sum(r[3] == 1 for r in R if r[1] == "cut"))
for k in ("cut", "not cut", "no runs to speak of"):
    print("\n" + k); [print(f"{v:5} {x}") for x, v in collections.Counter(r[2] for r in R if r[1] == k).most_common(25)]
if len(sys.argv) > 3: json.dump(R, open(sys.argv[3], "w"), indent=0)
