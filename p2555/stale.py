"""stale.py COMPILER: what a caller may believe after `find`.  Every write stores 3
(an index that is good) or 9 (one that is not); the caller then reads element c.
It must be refused exactly when some way through leaves 9."""
import collections, itertools, subprocess, sys, tempfile, re
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import forms
from forms import *
cc = sys.argv[1]; T = Path(tempfile.mkdtemp())
END = {"flag": "match r { Yes => { unit }, No => { unit }, };", "num": "match r { At(k) => { unit }, Missing => { unit }, };", "opt": "match r { Some(k) => { unit }, None => { unit }, };",
 "heap": "release_heap(r);", "ans": "match r { With(k) => { release_heap(k) }, Bare => { unit }, };", "opth": "match r { Some(k) => { release_heap(k) }, None => { unit }, };"}
PLACE = {"sum": ("let c = Option<usize>::Some(usize(2));", TARGET["sum"][4], ""), "payload": ("let c = Option<usize>::Some(usize(2));", TARGET["sum"][4], ""), "scalar": ("let c = usize(2);", "c", ""), "field": ("let c = P { a: usize(2), b: usize(9) };", "c@a", ""), "ring": (new("d", "") + " let c = Ring { data: d, head: usize(2) };", "c@head", "let Ring { data, head } = c; release_heap(data);")}
def make(c, vals):
    res, target, shape, w = c
    b = body(res, target, shape, w)
    # the writes carry 1, 2, 5 for hit, end, step
    if target in ("sum", "payload"):
        for old, v in zip((1, 2, 5), vals): b = b.replace("Some(usize(%d))" % old, "Some(usize(X%d))" % v).replace("store(k, usize(%d))" % old, "store(k, usize(X%d))" % v)
    k = "store(w%s, usize(%d))"; f = {"scalar": "", "field": "@a", "ring": "@head"}.get(target, "@none")
    for old, v in zip((1, 2, 5), vals): b = b.replace(k % (f, old), "store(w%s, usize(X%d))" % (f, v))
    b = b.replace("usize(X", "usize(")
    place, see, fin = PLACE[target]; own = res in OWN
    undo = "let Ring { data, head } = c; release_heap(data); " if target == "ring" else ""
    pre = place + (new("h", undo) if own else "")
    return DECL + b + f"fn go(s: span<read,u8>, n: usize) -> unit {{ if (len(s) < usize(5)) {{ return unit; }} else {{ unit }}; {pre} let r = loan_write(c) {{ |w| find(w, {'h, ' if own else ''}n) }}; {END.get(res, '')} let q = {see}; let v = read(element(s, q)); {fin} unit }}\nfn main() -> unit {{ unit }}\n"
def bad(c, v):
    _, _, shape, (h, e, s) = c; loop = shape in LOOPS; step = v[2] if s else 2
    out = [v[1] if e else 2, v[0] if h else step if loop else 2] + ([v[1] if e else step] if loop else [])
    return any(x > 4 for x in out)
def one(x):
    c, v = x; p = T / f"{'-'.join(map(str, c[:3]))}{''.join(map(str, c[3]))}{''.join(map(str, v))}.nl"; p.write_text(make(c, v))
    q = subprocess.run([cc, "--check", str(p)], capture_output=True, text=True); m = re.search(r"\[([A-Z0-9-]+)\]", q.stderr); got = "ok" if not q.returncode else m.group(1)
    p.unlink() if bad(c, v) == (got != "ok") else None
    return x, bad(c, v), got
X = []
for c in cells():
    if c[1] in PLACE: X += [(c, tuple(v)) for v in itertools.product(*[(3, 9) if a else (0,) for a in c[3]])]
with ThreadPoolExecutor(4) as e: R = list(e.map(one, X))
print(len(X), collections.Counter((b, g) for _, b, g in R))
print("FALSE ACCEPT", [x for x, b, g in R if b and g == "ok"][:5]); g = collections.Counter((x[0][1], x[0][2], x[0][0], q) for x, b, q in R if not b and q != "ok"); print("refused right", sum(g.values()), g.most_common(12)); print(T)
