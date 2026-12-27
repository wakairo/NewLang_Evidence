"""Random programs that exchange heap arrays through refs that can name one place. An accepted one must run clean.
usage: exfuzz.py NEWLANGC SEED COUNT"""
HOT = 0.35
import random, subprocess, sys, os, tempfile, collections
from concurrent.futures import ThreadPoolExecutor
H="""struct Text { data: HeapArray<u8>, used: usize }
fn end_text(t: Text) -> unit { let Text { data, used } = t; release_heap(data) }
fn top(s: span<read,u8>) -> u8 { if (len(s) > usize(1)) { read(element(s, usize(1))) } else { u8(0) } }
"""
class G:
    def __init__(s,r): s.r=r; s.k=0
    def name(s): s.k+=1; return f"v{s.k}"
    def stmts(s,n,depth,spans,fn):
        spans=list(spans); out=[]
        for _ in range(n): out.append(s.stmt(depth,spans,fn))
        return " ".join(out)
    def stmt(s,depth,spans,fn):
        r=s.r; x=r.choice("ab"); y="b" if x=="a" else "a"; k=r.choice([0,1,2,2,3,4]); m=r.choice([1,2,3,4,5])
        kinds=["guard"]*3+["touch"]*4+["exch"]*3+["take","put"]+(["span"]*2 if r.random()<HOT else [])+(["use"]*8 if spans else [])+["read"]
        if fn: kinds+=["call"]*3
        if depth: kinds+=["if"]*2+["loop"]*2+["block"]*2
        q=r.choice(kinds)
        if q=="guard": return f"if (len(array_span({x}@data)) <= usize({k})) {{ return unit; }} else {{ unit }};"
        if q=="touch":
            t=f"store(element(array_span({x}@data), usize({k})), u8({m}));"
            return t if r.random()<.6 else f"if (len(array_span({x}@data)) > usize({k})) {{ {t} }} else {{ unit }};"
        if q=="exch":
            f=r.choice(["{ unit }","{ return unit; }"])
            return f"match try_heap_array<u8>(usize({m})) {{ None => {f}, Some(big) => {{ release_heap(replace({x}@data, big)); }} }};"
        if q=="take":
            i,j=s.name(),s.name()
            return f"match try_heap_array<u8>(usize({m})) {{ None => {{ unit }}, Some(big) => {{ let {i} = replace({x}@data, big); let {j} = replace({y}@data, {i}); release_heap({j}); }} }};"
        if q=="put":
            i,j=s.name(),s.name()
            return f"match try_heap_array<u8>(usize({m})) {{ None => {{ unit }}, Some(big) => {{ let {i} = replace({x}@data, big); {s.stmts(1,0,spans,fn) if r.random()<.5 else ''} let {j} = if (c) {{ replace({x}@data, {i}) }} else {{ {i} }}; release_heap({j}); }} }};".replace("return unit;","unit")
        if q=="span": n=s.name(); spans.append(n); return f"let {n} = array_span({x}@data);"
        if q=="use":
            n=r.choice(spans); return f"if (len({n}) > usize({k})) {{ store(element({n}, usize({k})), u8({m})); }} else {{ unit }};"
        if q=="read": n=s.name(); return f"let {n} = top(array_span({x}@data));"
        if q=="call": return f"f{r.randrange(fn)}({x}, {r.choice('ab')}, {r.choice(['c','true','false'])}, {r.choice(spans+['array_span('+r.choice('ab')+'@data)'])});"
        n=r.randint(1,3)
        if q=="block": return "{ "+s.stmts(n,depth-1,spans,fn)+" unit };"
        if q=="if": return f"if (c) {{ {s.stmts(n,depth-1,spans,fn)} unit }} else {{ {s.stmts(r.randint(0,2),depth-1,spans,fn)} unit }};"
        i=s.name(); return f"loop ({i} = usize(0)) {{ if ({i} >= usize({r.randint(1,3)})) {{ break unit; }} else {{ unit }}; {s.stmts(n,depth-1,spans,fn)} continue({i} + usize(1)); }};"
def program(seed):
    r=random.Random(seed); g=G(r); t=H; nf=r.randint(1,3)
    for i in range(nf): t+=f"fn f{i}(a: ref<write,Text>, b: ref<write,Text>, c: bool, s: span<write,u8>) -> unit {{ {g.stmts(r.randint(1,4),2 if i==nf-1 else 1,["s"] if r.random()<HOT else [],i)} unit }}\n"
    calls="".join(f"loan_write(z) {{ |y| loan_write(t) {{ |w| loan_write(u) {{ |v| f{nf-1}({p}, {c}, array_span(y)) }} }} }}; " for p in (["w, v","v, w"] if r.random()<.6 else ["w, v","w, w"]) for c in ("true","false"))
    return t+("fn main() -> unit { match try_heap_array<u8>(usize(3)) { None => { unit }, Some(p) => { match try_heap_array<u8>(usize(5)) { None => { release_heap(p) }, Some(q) => { let z = Array<u8,3>{u8(1), u8(2), u8(3)}; let t = Text { data: p, used: usize(0) }; let u = Text { data: q, used: usize(0) }; "+calls+"end_text(t); end_text(u) } } } } }\n")
def one(seed):
    with tempfile.TemporaryDirectory(prefix="exf-") as d:
        p=d+"/a.nl"; open(p,"w").write(program(seed))
        r=subprocess.run([N,"--check",p],capture_output=True,text=True,timeout=120)
        if r.returncode:
            c=r.stderr.split("[")[1].split("]")[0] if "[" in r.stderr else "?"+str(r.returncode)
            return seed,c
        c=subprocess.run([N,p],capture_output=True,text=True)
        if c.returncode: return seed,"!NOC"
        open(d+"/a.c","w").write(c.stdout)
        g=subprocess.run(["gcc-14","-std=c17","-w","-O0","-fsanitize=address,undefined",d+"/a.c","-o",d+"/a"],capture_output=True)
        if g.returncode: return seed,"!CC"
        x=subprocess.run([d+"/a"],capture_output=True,text=True,timeout=60)
        return seed,"ok" if not x.returncode else "!RUN"
if __name__=="__main__":
    HOT=float(sys.argv[4]) if len(sys.argv)>4 else HOT
    N,S,C=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
    if C==0: print(program(S)); sys.exit()
    with ThreadPoolExecutor(4) as p: R=list(p.map(one,range(S,S+C)))
    print(collections.Counter(c for _,c in R)); print([x for x in R if x[1][0] in "!?" or "INTERNAL" in x[1]][:12])
