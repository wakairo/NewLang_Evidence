#!/usr/bin/env python3
"""The programs of gen.py with functions that `assert` something about their parameters, and calls of them.
usage: gen_stops.py <newlangc> <outdir> <count> <seed>"""
import sys,random,os,re
from multiprocessing import Pool
from gen import gen,ok
def more(cc,p,r):
    gen(cc,p,r); t=open(p).read(); F={}
    for m in re.finditer(r'^fn (n|r|opt|sum|o|t)(\d+)\(',t,re.M): F.setdefault(m[1],[]).append(m[1]+m[2])
    P=[]; K=[]
    for i in range(5):
        k=r.choice([3,16,31,100,255,1000,1000000]); K.append(k)
        e=r.choice(["a <= b","a < len(s)","a <= len(s)",f"a <= usize({k})",f"b >= usize({k})","a <= len(s) && b <= len(s) - a","a <= b && b <= len(s)"])
        pre=f"let n = len(s); assert({e.replace('len(s)','n')});" if r.random()<.5 else f"assert({e});"
        if r.random()<.3: pre+=f" let c = a / usize(2); assert(c <= usize({k}));"
        new=t+f"fn p{i}(s: span<read,u8>, a: usize, b: usize) -> usize {{ {pre} {r.choice(['a','b','a / usize(3)','usize(1)'])} }}\n"
        if ok(cc,p,new): t=new; P.append(f"p{i}")
    def val():
        c=r.randrange(6); a,b=r.choice("ab"),r.choice(["a","b","len(s)",f"usize({r.choice(K)})"])
        if c==0: return a
        if c==1: return f"if ({a} < {b}) {{ {a} }} else {{ {b} }}"
        if c<5 and F.get("n"): return f"{r.choice(F['n'])}(s, {a}, {b})"
        if F.get("r"): return f"{r.choice(F['r'])}(s, {a}, {b})@{r.choice('ab')}"
        return b
    n=0
    for i in range(60):
        if n==10 or not P: break
        f=r.choice(P); c=r.randrange(7); k=r.choice(K)
        if c<3: b=f"let x = {val()}; let y = {val()}; {f}(s, x, y)"
        elif c==3 and F.get("opt"): b=f"match {r.choice(F['opt'])}(s, a, b) {{ None => {{ usize(0) }}, Some(v) => {{ {f}(s, v, {r.choice(['a','b','len(s)'])}) }}, }}"
        elif c==4 and F.get("sum"): b=f"match {r.choice(F['sum'])}(s, a, b) {{ At(v) => {{ {f}(s, v, b) }}, Two(v) => {{ {f}(s, v@a, v@b) }}, No => {{ usize(0) }}, }}"
        elif c>4 and F.get("o"):
            new=t+f"fn c{n}(q: ref<write,O>, s: span<read,u8>, a: usize, b: usize) -> usize {{ if (read(q@k) > {r.choice(['b','len(s)',f'usize({k})'])}) {{ return usize(0); }} else {{ unit }}; {r.choice(F['o'])}(q, s, a, b); {f}(s, read(q@k), b) }}\n"
            if ok(cc,p,new): t=new; n+=1
            continue
        else: b=f"if (a <= {r.choice(['b','len(s)',f'usize({k})'])}) {{ {f}(s, a, {r.choice(['b','len(s)'])}) }} else {{ {f}(s, usize(0), b) }}"
        new=t+f"fn c{n}(s: span<read,u8>, a: usize, b: usize) -> usize {{ {b} }}\n"
        if ok(cc,p,new): t=new; n+=1
    ok(cc,p,t)
if __name__=="__main__":
    cc,out,count,seed=sys.argv[1:]; os.makedirs(out,exist_ok=True)
    with Pool(4) as pool: pool.starmap(more,[(cc,f"{out}/s{seed}_{i}.nl",random.Random(f"stops{seed}:{i}")) for i in range(int(count))])
