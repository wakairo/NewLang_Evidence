#!/usr/bin/env python3
"""Replace functions, ask the record which callers can be left alone, and check every one of them again.

usage: swap.py [--forget KIND] [--mutants N] [--naive] [--part I/N] [--with DIR] <newlangc> <workdir> <out.json> program.nl ...

For one function f and a new implementation B:
  1. the record answers for each function that reaches f: left alone, or to be done again;
  2. the functions to be done again are taken out (their callers see only the facts that somebody uses);
  3. the compiler of today, which opens every body, checks all the rest with B in place.
A refusal in step 3 is a MISS: the record said that a proof still holds and the checker does not agree.
--forget leaves one kind of fact (keep, same, hi, lo, le, ge), BODY, `origin` (facts that follow from a
deeper callee) or `shape` (two parameters that are the same place) out of the record, to see that misses are found.
--with takes the new implementations from DIR/<name of the program>.nl instead of making them; a function
there that the program does not have is a helper of theirs, and is added to the program first."""
import sys,json,random,re,time,argparse,os
from multiprocessing import Pool
from uses import *
OPS=[("<=","<"),("<",  "<="),(">=",">"),(">",">="),("==","!="),("!=","=="),("+","-"),("-","+"),("&&","||"),("||","&&"),("*","+")]
def mutants(u,n,rng,count):
    t=u.text0[n]; i=t.index("{"); h,b=t[:i],t[i:]; out=[]
    sites=[(m.start(),m.end(),dict(OPS)[m[1]]) for m in re.finditer(r'(?<= )(<=|<|>=|>|==|!=|\+|-|&&|\|\||\*)(?= )',b)]
    for m in re.finditer(r'\b([ui](?:8|16|32|64|size))\((\d+)\)',b): sites+=[(m.start(2),m.end(2),str(int(m[2])+1)),(m.start(2),m.end(2),str(max(0,int(m[2])-1))),(m.start(2),m.end(2),"0")]
    sites+=[(m.start(),m.end(),"") for m in re.finditer(r'store\([^;{}]*\);',b)]
    for p,ty in u.f[n]["params"]:       # one more write, and one more exchange
        g=re.fullmatch(r'ref<\s*write\s*,\s*(.*)>',ty)
        if g:
            for kind,place in u.frame(n):
                u.S=set(); u.n=900
                try: sites+=[(1,1," "+u.wr(place,u.typeof(place,n),True))]
                except No: pass
    rng.shuffle(sites)
    for a,z,x in sites:
        if len(out)==count: break
        c=h+b[:a]+x+b[z:]
        if c!=t and u.check(u.join([c if y==n else u.text0[y] for y in u.closure(n,{n:c})]))[0]: out.append(c)
    return out
def one(job):
    path,a=job; ck=Checker(a.cc,a.wd); u=Uses(open(path).read(),ck); key="/".join(path.split("/")[-2:]).rsplit(".",1)[0]; given={}
    if a.given:
        v=Uses(u.base+"\n"+open(f"{a.given}/{key.split('/')[-1]}.nl").read(),ck); old=set(u.f)
        u=Uses(u.src+"\n"+"\n".join(t for n,t in v.text0.items() if n not in old),ck); given={n:t for n,t in v.text0.items() if n in old}
    if not ck(u.src)[0]: return key,None
    rng=random.Random(key); t0=time.time(); R={n:u.record(n) for n in u.nodes()}; trec=time.time()-t0; runs=ck.runs
    if a.forget:
        for n in R:
            if R[n]: 
                if a.forget==BODY: R[n]={g:x for g,x in R[n].items() if x!=BODY}
                elif a.forget!="origin": R[n]={g:x if x==BODY else frozenset(y for y in x if y[0]!=a.forget) for g,x in R[n].items()}
        if a.forget=="origin": u.origin=lambda g,x:{}
        if a.forget=="shape": R={n:U for n,U in R.items() if not n[1]}; u.safe=lambda *x:True
    need={}; down=lambda node,U:[((g,sh),x) for g,xs in (U or {}).items() if xs!=BODY for sh in u.shapes(u.node_text(node)).get(g,()) for x in xs]
    todo=[y for n,U in R.items() for y in down(n,U)]; seen=set()
    while todo:
        g,x=todo.pop()
        if (g,x) in seen: continue
        seen.add((g,x)); need.setdefault(g[0],set()).add(x)
        todo+=down(g,u.origin(g,x))
    rows=[]
    part,parts=map(int,a.part.split("/"))
    for i,f in enumerate(u.f):
        if i%parts!=part: continue
        up=[n for n in u.f if n!=f and f in u.closure(n)]
        if not up or f=="main" or u.f[f]["pre"].startswith("export"): continue
        Bs=[]
        if a.given and f not in given: continue
        if given: Bs=[("rewritten",given[f])]
        elif u.able(f):
            N=need.get(f,set()); Bs=[("signature",u.weak(f,())),]
            if N: Bs.append(("all used facts",u.weak(f,N)))
            if len(N)>1: Bs+=[("one fact less",u.weak(f,N-{x})) for x in sorted(N,key=str)]
        if not given: Bs+=[("mutant",m) for m in mutants(u,f,rng,a.mutants)]
        for kind,B in Bs:
            over={f:B}
            if not ck(u.join([over.get(x,u.text0[x]) for x in u.closure(f,over)]))[0]: continue
            lost={x[0] for x,U in R.items() if x[0] in up and (U is None or not u.kept(x,U,over))}; again=[n for n in up if n in lost]
            row=dict(f=f,kind=kind,up=len(up),again=again,miss=None,direct=sum(f in u.calls[n] for n in up),again_direct=sum(f in u.calls[n] for n in again))
            ts={n:over.get(n,t) for n,t in u.text0.items()}; stuck=False
            for n in again:
                called=any(n in u.calls[m] for m in u.f if m!=n and m not in again)
                if not called: ts.pop(n)
                elif u.able(n): ts[n]=u.weak(n,need.get(n,()))
                else: stuck=True
            # functions taken out can only be missed by others that were taken out
            live=True
            while live:
                live=False
                for n in list(ts):
                    for c in u.callees(ts[n]):
                        if c not in ts: ts[c]=u.weak(c,need.get(c,())) if u.able(c) else u.text0[c]; live=True
            r=ck(u.join(list(ts.values())))
            if not r[0]:
                row["miss"]=r[1]; row["stuck"]=stuck; row["B"]=B[:1500]
                # Each proof still holds with the facts that B is shown to give, and only the check that opens B cannot see it.
                row["only_today"]=all(u.alone(x,{g:xs if xs==BODY else frozenset(y for y in xs if all(u.holds(g,y,over,sh) for sh in u.shapes(u.node_text(x)).get(g,()))) for g,xs in U.items()})[0]
                                      for x in u.nodes() if x[0] in up and x[0] not in again for U in [R[x] if x in R else u.record(x)]) and all(Uses.safe(u,f,sh,over) for x in u.nodes() if x[0] not in again for sh in u.shapes(u.node_text(x)).get(f,()))
            if again:
                r=ck(u.join([over.get(n,t) for n,t in u.text0.items()])); row["too_careful"]=r[0]; row["today"]=r[1]
            else: row["today"]=row["miss"] or ""
            if a.naive and f in u.f:
                row["naive_direct"]=row["direct"] if any(not u.holds(f,x,over) for x in u.facts(f)) else 0
            rows.append(row)
    return key,dict(record={n[0]+"".join(f" {p}={q}" for p,q in n[1]):{g:(x if x==BODY else sorted(map(list,x),key=str)) for g,x in U.items()} if U is not None else None for n,U in R.items() if U or U is None},functions=len(u.f),record_s=round(trec,2),record_runs=runs,rows=rows)
def main():
    p=argparse.ArgumentParser(); p.add_argument("--forget"); p.add_argument("--mutants",type=int,default=5); p.add_argument("--part",default="0/1"); p.add_argument("--naive",action="store_true"); p.add_argument("--with",dest="given")
    p.add_argument("cc"); p.add_argument("wd"); p.add_argument("out"); p.add_argument("programs",nargs="+"); a=p.parse_args(); os.makedirs(a.wd,exist_ok=True)
    with Pool(4) as pool: res=dict(pool.imap_unordered(one,[(x,a) for x in a.programs],chunksize=1))
    json.dump(res,open(a.out,"w"),indent=1,ensure_ascii=False)
    rows=[(k,r) for k,v in res.items() if v for r in v["rows"]]; lim=lambda r:any(x in (r["miss"] or "") for x in LIMIT)
    miss=[(k,r) for k,r in rows if r["miss"] and not lim(r) and not r.get("only_today")]
    print("programs",len(res),"refused at the start",sum(v is None for v in res.values()),"functions",sum(v["functions"] for v in res.values() if v),"with a record that is not empty",sum(len(v["record"]) for v in res.values() if v),"record",round(sum(v["record_s"] for v in res.values() if v),1),"s")
    print("swaps",len(rows),"| proofs above them",sum(r["up"] for _,r in rows),"to do again",sum(len(r["again"]) for _,r in rows),"| direct callers",sum(r["direct"] for _,r in rows),"again",sum(r["again_direct"] for _,r in rows),*(["again if every fact counts",sum(r["naive_direct"] for _,r in rows)] if a.naive else []))
    print("MISSES",len(miss),"| the facts are enough but opening the body does not show it",sum(bool(r["miss"] and r.get("only_today")) for _,r in rows),"| refused only by a limit",sum(lim(r) for _,r in rows),"| swaps with something to do again",sum(bool(r["again"]) for _,r in rows),"of these today's check passes",sum(bool(r["again"]) and r["too_careful"] for _,r in rows),"| today's check refuses the swap",sum(bool(r["today"]) for _,r in rows))
    for k,r in miss[:12]: print("  MISS",k,r["f"],r["kind"],r["again"],r["miss"][:150])
if __name__=="__main__": main()
