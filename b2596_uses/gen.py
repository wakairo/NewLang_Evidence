#!/usr/bin/env python3
"""Small random programs whose functions lean on facts of their callees. usage: gen.py <newlangc> <outdir> <count> <seed>
A function is kept only if the compiler of today accepts the program with it."""
import sys,random,os,subprocess
HEAD="struct O { pos: usize, bad: bool, k: usize }\nstruct T { data: HeapArray<u8>, more: HeapArray<u8>, used: usize, o: O }\nstruct R { a: usize, b: usize }\nsum S { At(usize), Two(R), No }\n"
def ok(cc,p,t):
    open(p,"w").write(t); return subprocess.run([cc,"--errors=one","--check",p],capture_output=True).returncode==0
def gen(cc,p,r):
    t=HEAD; F={k:[] for k in("n","r","opt","sum","o","t","w")}   # functions by shape
    n=0
    def k(): return r.choice([1,2,3,5,7,16,31,100,255,1000])
    def num(d=0):          # an expression of type usize over a, b, s; may fail the check, then it is thrown away
        c=r.randrange(9 if d<3 else 4)
        if c<2: return r.choice("ab")
        if c==2: return f"usize({k()})"
        if c==3: return "len(s)"
        if c in(4,5) and F["n"]: return f"{r.choice(F['n'])}(s, {num(d+1)}, {num(d+1)})"
        if c==6: return f"{{ {num(d+1)} / usize({k()}) }}"
        if c==7 and F["r"]: return f"{r.choice(F['r'])}(s, {num(d+1)}, {num(d+1)})@{r.choice('ab')}"
        return f"{{ {num(d+1)} {r.choice('+--*')} {num(d+1)} }}"
    def low(x,y): return f"if ({x} < {y}) {{ {x} }} else {{ {y} }}"
    def body(shape):
        x,y=num(1),num(1); K=f"usize({k()})"; z=r.choice(["a","b","len(s)",K]); w=r.choice(["a","b","len(s)",K])
        if shape=="n":
            return r.choice([low(z,w),f"let x = {x}; if (x < {z}) {{ x }} else {{ {z} }}",f"let x = {x}; if (x > {z}) {{ x }} else {{ {z} }}",x,f"let x = {x}; let y = {z}; y - x",f"let x = {x}; if (x < len(s)) {{ usize(read(element(s, x))) }} else {{ {w} }}",
              f"let x = {x}; x * {K}",f"let x = {x}; {w} / {{ x + usize(1) }}",f"let x = {x}; usize(read(element(s, x)))",f"loop (i = usize(0)) {{ if (i >= {z}) {{ return i; }} else {{ unit }}; continue(i + usize(1)); }}",
              f"let x = {x}; len(subspan(s, usize(0), x))"]+
              ([f"match {r.choice(F['opt'])}(s, {x}, {y}) {{ None => {{ {w} }}, Some(v) => {{ {r.choice(['v','v + usize(1)','v * '+K,'usize(1000) - v','len(s) - v'])} }}, }}"]*3 if F["opt"] else [])+
              ([f"match {r.choice(F['sum'])}(s, {x}, {y}) {{ At(v) => {{ {r.choice(['v + usize(1)','v * '+K,z+' - v'])} }}, Two(v) => {{ {r.choice(["v@a","v@a * "+K,"v@b + usize(1)"])} }}, No => {{ {w} }}, }}"]*2 if F["sum"] else []))
        if shape=="r": return r.choice([f"R {{ a: {x}, b: {y} }}",f"let x = {low(z,w)}; R {{ a: x, b: {y} }}",f"R {{ a: {low(z,w)}, b: {low(w,K)} }}"])
        if shape=="opt": return r.choice([f"let x = {x}; if (x < {z}) {{ Option<usize>::Some(x) }} else {{ Option<usize>::None }}",f"if (a < {K}) {{ Option<usize>::Some(a) }} else {{ Option<usize>::None }}",f"Option<usize>::Some({x})"])
        if shape=="sum": return r.choice([f"let x = {x}; if (x < {K}) {{ S::At(x) }} else {{ S::No }}",f"let x = {low(z,K)}; if (a < b) {{ S::Two(R {{ a: {w}, b: x }}) }} else {{ S::At(x) }}"])
        if shape=="o":
            op=lambda:r.choice([f"store(q@pos, {num(1)});","store(q@bad, true);",f"store(q@k, {num(1)});",f"let p{r.randrange(99)} = read(q@pos);"]+[f"{f}(q, s, {num(1)}, {num(1)});" for f in F["o"]]+
              [f"let o{r.randrange(99)} = read(q@k); if (read(q@k) < {K}) {{ let c = read(q@k); {f}(q, s, a, b); let d = read(q@k) * usize(100000000000000); }} else {{ unit }}" for f in F["o"]])
            return " ".join(op() for _ in range(r.randrange(1,4)))+" unit"
        if shape in("t","w"):
            T=r.choice("tw") if shape=="w" else "t"
            fl=r.choice(["data","more"])
            ex=f"match try_heap_array<u8>({x}) {{ None => {{ unit }}, Some(h) => {{ release_heap(replace(t@{fl}, h)); unit }}, }}"
            put=f"let d = array_span(t@{fl}); let i = {x}; if (i < len(d)) {{ store(element(d, i), u8(1)); }} else {{ unit }}"
            op=[ex,put,f"store(t@used, {x})",f"store(t@o@pos, {x})","unit"]
            for f in F["t"]+F["w"]*2:
                if f[0]=="w": f+="(t, "+r.choice(["w","t"] if shape=="w" else ["t"])
                else: f+="("+T
                op+=[f"{f}, s, {x}, {y})",f"let d = array_span(t@{fl}); {f}, s, a, b); if (len(d) > usize(0)) {{ store(element(d, usize(0)), u8(2)); }} else {{ unit }}",
                     f"if (read(t@used) < {K}) {{ {f}, s, a, b); let d = read(t@used) * usize(100000000000000); }} else {{ unit }}",
                     f"let l = len(array_span(t@{fl})); {f}, s, a, b); if (l > usize(3)) {{ let v = read(element(array_span(t@{fl}), usize(3))); }} else {{ unit }}"]*2
            x=r.choice(op)
            if shape=="w" and "(t, " not in x: x=x.replace("t@",T+"@")
            return x+"; unit"
    sig={"n":"(s: span<read,u8>, a: usize, b: usize) -> usize","r":"(s: span<read,u8>, a: usize, b: usize) -> R","opt":"(s: span<read,u8>, a: usize, b: usize) -> Option<usize>","sum":"(s: span<read,u8>, a: usize, b: usize) -> S",
         "o":"(q: ref<write,O>, s: span<read,u8>, a: usize, b: usize) -> unit","w":"(t: ref<write,T>, w: ref<write,T>, s: span<read,u8>, a: usize, b: usize) -> unit","t":"(t: ref<write,T>, s: span<read,u8>, a: usize, b: usize) -> unit"}
    tries=0
    while n<14 and tries<160:
        tries+=1; sh=r.choice(r.choice(["n n n r opt sum o o t t","t t w w w n o"]).split()); f=f"{sh}{n}"
        new=t+f"fn {f}{sig[sh]} {{ {body(sh)} }}\n"
        if ok(cc,p,new): t=new; F[sh].append(f); n+=1
    ok(cc,p,t)
if __name__=="__main__":
    cc,out,count,seed=sys.argv[1:]; os.makedirs(out,exist_ok=True)
    from multiprocessing import Pool
    with Pool(4) as pool: pool.starmap(gen,[(cc,f"{out}/g{seed}_{i}.nl",random.Random(f"{seed}:{i}")) for i in range(int(count))])
