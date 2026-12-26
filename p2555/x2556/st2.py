import collections,itertools,re,subprocess,sys,tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from base import *
cc=sys.argv[1];T=Path(tempfile.mkdtemp())
END={"flag":"match r { Yes => { unit }, No => { unit }, };","num":"match r { At(k) => { unit }, Missing => { unit }, };","opt":"match r { Some(k) => { unit }, None => { unit }, };","heap":"release_heap(r);","ans":"match r { With(k) => { release_heap(k) }, Bare => { unit }, };","opth":"match r { Some(k) => { release_heap(k) }, None => { unit }, };"}
def mk(c,v,z,y):
    b=body(*c); 
    for o,x in zip((1,2,5),v): b=b.replace("w@a, usize(%d)"%o,"w@a, usize(X%d)"%x)
    b=b.replace("usize(X","usize("); own=c[0] in OWN
    return DECL+b+f"""fn go(s: span<read,u8>, n: usize, j: usize) -> unit {{ if (len(s) < usize(5)) {{ return unit; }} else {{ unit }};
 let c = Array<P,3>{{P {{ a: usize(2), b: usize(8) }}, P {{ a: usize(2), b: usize(8) }}, P {{ a: usize(2), b: usize(8) }}}}; {new('h','') if own else ''}
 let d = loan_write(c) {{ |x| let t = array_span(x); if (usize(3) == len(t)) {{ if (j < usize(3)) {{
 let e0 = element(t, usize({y})); store(e0@a, usize(2));
 let r = find(element(t, {z}), {'h, ' if own else ''}n); {END.get(c[0],'')}
 let q = read(e0@a); let k = read(element(s, q)); unit }} else {{ {'release_heap(h)' if own else 'unit'} }} }} else {{ {'release_heap(h)' if own else 'unit'} }} }}; unit }}
fn main() -> unit {{ unit }}
"""
def bad(c,v,z,y):
    if z=="usize(1)" and y!=1: return False
    _,_,shape,(h,e,s)=c; loop=shape in LOOPS; st=v[2] if s else 2
    return any(x>4 for x in [v[1] if e else 2, v[0] if h else st if loop else 2]+([v[1] if e else st] if loop else []))
def one(a):
    n,x=a; p=T/f"{n}.nl"; p.write_text(mk(*x)); q=subprocess.run([cc,"--check",str(p)],capture_output=True,text=True); m=re.search(r"\[([A-Z0-9-]+)\]",q.stderr); return x,bad(*x),"ok" if not q.returncode else m.group(1)
X=[(c,v,z,y) for c in cells() if c[1]=="field" for v in itertools.product(*[(3,9) if a else (0,) for a in c[3]]) for z,y in (("usize(1)",1),("usize(1)",0),("j",1))]
with ThreadPoolExecutor(4) as e: R=list(e.map(one,enumerate(X)))
print(len(X),collections.Counter((b,g) for _,b,g in R)); print("FALSE ACCEPT",[x for x,b,g in R if b and g=="ok"][:5])
E=collections.defaultdict(set)
for (c,v,z,y),b,g in R:
    if not b and not c[3][2]: E[c[0],c[1],c[3],v,z,y].add(g=="ok")
print("split",sum(len(x)>1 for x in E.values()),len(E)); G=collections.Counter((c[2],z,y,g) for (c,v,z,y),b,g in R if not b and not c[3][2]); [print(*k,n) for k,n in sorted(G.items())]
