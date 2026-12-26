"""zrun.py COMPILER: run the scalar and span forms of zero.py; the place of the caller and the owner."""
import subprocess,sys
from zero import *
from concurrent.futures import ThreadPoolExecutor
def use(t):
    d={"heap":"release_heap(r);","ans":"match r { Bare => { unit }, With(k) => { release_heap(k) }, };","oh":"match r { None => { unit }, Some(k) => { release_heap(k) }, };"}
    return d.get(t,"")
def one(c):
    t,w,p,s=c
    own=t in("heap","ans","oh"); mk="let h = match try_heap_array<u8>(usize(2)) { None => { return unit; }, Some(z) => { z }, };" if own else ""
    a="h, " if own else ""
    src=prog(*c)
    if w=="scalar": body=f"let c = usize(9); let r = loan_write(c) {{ |w| find(w, {a}n) }}; {use(t)} assert(c == want)"
    else: body=f"let c = P {{ a: usize(9), b: usize(9) }}; let r = loan_write(c) {{ |w| find(w, {a}n) }}; {use(t)} assert(c@a == want)"
    hit=4 if p in("hit","both") else 9; end=4 if p in("end","both") else 9
    vals=((0,end),(1,end if s!="if" else hit),(2,hit if s!="if" else end),(5,hit if s!="if" else end))
    src+=f"fn run(n: usize, want: usize) -> unit {{ {mk} {body} }}\nfn main() -> unit {{ "+" ".join(f"run(usize({n}), usize({v}));" for n,v in vals)+" unit }\n"
    f="z_"+"_".join(c); open(f+".nl","w").write(src); q=subprocess.run([sys.argv[1],f+".nl"],capture_output=True,text=True)
    if q.returncode: return c,q.stderr[:200]
    open(f+".c","w").write(q.stdout); g=subprocess.run(["gcc-14","-std=c17","-O1","-fsanitize=address,undefined",f+".c","-o",f+".x"],capture_output=True,text=True)
    if g.returncode: return c,"CC "+g.stderr[:200]
    x=subprocess.run(["./"+f+".x"],capture_output=True,text=True); return c,"ok" if not x.returncode else x.stderr[:200]
import collections
with ThreadPoolExecutor(4) as e: R=list(e.map(one,[c for c in C if c[1]!="span"]))
print(collections.Counter(r for _,r in R).most_common(4)); print([r for r in R if r[1]!="ok"][:3])
