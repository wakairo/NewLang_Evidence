#!/usr/bin/env python3
"""Which `assert`s at the entry of a function can the compiler show at each call, and does that survive a new callee?

usage: stops.py [--swap] [--mutants N] [--with DIR] [--forget KIND] <newlangc> <workdir> <out.json> program.nl ...

An entry premise is an `assert(P)` that stands before anything else in the body but `let`s without an effect. For each call
the check is asked for P with the arguments of that call: `assert`s that come earlier in the callee may be used, nothing
else of it. The answer is `shown` or `left`; a program is never refused for it. Without the answer nothing is unsafe: the
`assert` still stops the program. So this record is apart from the record of uses.py: `used` is what the proof of safety
of a caller needs, `why` is what one call needs to show that it does not stop, and neither may be mixed into the other.

--swap replaces functions as swap.py does. For every call whose premise was shown, the record says `kept` or `again`; then
the check of today, which opens every body, is asked again for all that were kept. A `kept` that it cannot show is a MISS.
If B breaks the proof of safety of a function on the way, today's check refuses with or without the question; such a
`kept` cannot be judged here (`unsafe`), and swap.py is the test of that record."""
import sys,json,random,re,argparse,os
from multiprocessing import Pool
from uses import *
from havoc import blank
from swap import mutants
FREE=r'(?:len|read|subspan|element|array_span|usize|isize|[iu](?:8|16|32|64))'
def entry(u,n,text=None):
    """[(statements before the assert, P)] with the names of the callee."""
    t=text or u.text0[n]; b=blank(t); i=b.index("{")+1; before=[]; out=[]
    while True:
        m=re.compile(r'\s*(?:let\s+[^=;]+=(?!=)([^;]*);|assert\((.*?)\);)',re.S).match(b,i)
        if not m: return out
        s=b[m.start():m.end()].strip(); e=m[1] if m[1] is not None else m[2]
        if any(not re.fullmatch(FREE,c) for c in re.findall(r'(\w+)\s*\(',e)) or re.search(r'\b(if|match|loop|loan_\w+)\b|\|',e.replace("||","")): return out
        if m[2] is not None: out.append((list(before),m[2]))
        before.append(s); i=m.end()
def sites(u,n,g,shape=()):
    """The calls of g in the text of n: (start of the name, end of the call, arguments)."""
    t=u.text0[n]; b=blank(t); k=b.index("{"); out=[]
    for m in re.finditer(r'(?<![\w@])'+g+r'\s*\(',b):
        if m.start()<k: continue
        d=1; j=m.end()
        while d: d+={"(":1,")":-1}.get(b[j],0); j+=1
        out.append((m.start(),j,split(t[m.end():j-1])))
    return out
def asked(u,n,g,site,pre,P,probe=True):
    """The text of n with the question in front of one call."""
    a,z,args=site; ps=[p for p,_ in u.f[g]["params"]]; names=re.findall(r'\blet\s+([^=;]+?)\s*=(?!=)'," ".join(pre)); own=set()
    for x in names: own|=set(re.findall(r'\b[a-z_]\w*',re.sub(r'\w+\s*:(?!:)','',x)))
    def sub(s):
        for p in ps: s=re.sub(r'(?<![\w@])'+p+r'(?!\w|\s*:(?!:))',"hv_a_"+p,s)
        for x in own: s=re.sub(r'(?<![\w@])'+x+r'(?!\w|\s*:(?!:))',"hv_l_"+x,s)
        return s
    q="".join(f"let hv_a_{p} = {x}; " for p,x in zip(ps,args))+" ".join(sub(s) for s in pre)+" "
    if probe: q+=f"if ({sub(P)}) {{ unit }} else {STOP}; "
    t=u.text0[n]; return t[:a]+"{ "+q+f"{g}({', '.join('hv_a_'+p for p in ps)})"+" }"+t[z:]
class Stops(Uses):
    def under(s,n,text,f):
        old=s.text0[n]; s.text0[n]=text
        try: return f()
        finally: s.text0[n]=old
    def full(s,node,text,over={}):
        """The check of today: every body is open."""
        def f():
            c=s.closure(node[0],over); own=[over.get(x,s.text0[x]) for x in c]
            if node[1]: own.append(s.node_text(node))
            return s.check(s.join(own))
        return s.under(node[0],text,f)
def questions(u,over={}):
    """(caller node, callee, number of the call, number of the premise) -> text of the caller with the question."""
    out={}
    for node in u.nodes():
        for g in dict.fromkeys(u.calls[node[0]]):
            E=entry(u,g,over.get(g))
            if E:
                for i,st in enumerate(sites(u,node[0],g)):
                    for j,(pre,P) in enumerate(E): out[node,g,i,j]=(asked(u,node[0],g,st,pre,P),asked(u,node[0],g,st,pre,P,False),(tuple(pre),P))
    return out
def one(job):
    path,a=job; ck=Checker(a.cc,a.wd); u=Stops(open(path).read(),ck); key="/".join(path.split("/")[-2:]).rsplit(".",1)[0]
    if not ck(u.src)[0]: return key,None
    given={}
    if a.given and os.path.exists(f"{a.given}/{key.split('/')[-1]}.nl"):
        v=Uses(u.base+"\n"+open(f"{a.given}/{key.split('/')[-1]}.nl").read(),ck); old=set(u.f)
        u=Stops(u.src+"\n"+"\n".join(t for n,t in v.text0.items() if n not in old),ck); given={n:t for n,t in v.text0.items() if n in old}
    Q=questions(u); R={}; rows=[]
    for k,(t,plain,_) in Q.items():
        if not u.full(k[0],plain)[0]: R[k]=("cannot ask",None); continue
        if not u.full(k[0],t)[0]: R[k]=("left",None); continue
        U=u.under(k[0][0],t,lambda:u.least_use(k[0])); R[k]=("shown",U)
    if a.forget and a.forget!="origin":
        for k,(w,U) in R.items():
            if U: R[k]=(w,{g:x for g,x in U.items() if x!=BODY} if a.forget==BODY else {g:x if x==BODY else frozenset(y for y in x if y[0]!=a.forget) for g,x in U.items()})
    if a.forget=="origin": u.origin=lambda g,x:{}
    entries={g:len(entry(u,g)) for g in u.f if entry(u,g)}
    res=dict(entries=entries,asserts=len(re.findall(r'\bassert\(',blank(u.src))),in_main=sum(len(re.findall(r'\bassert\(',blank(t))) for n,t in u.text0.items() if n=="main" or n.startswith("check")),
        uncalled=[g for g in entries if not any(k[1]==g for k in Q)],
        calls=[dict(caller=k[0][0]+"".join(f" {p}={q}" for p,q in k[0][1]),callee=k[1],call=k[2],premise=k[3],P=Q[k][2][1],answer=w,why={g:x if x==BODY else sorted(map(list,x),key=str) for g,x in U.items()} if U else None) for k,(w,U) in R.items()])
    if a.swap:
        rng=random.Random(key); need={}
        for k,(w,U) in R.items():
            for g,xs in (U or {}).items():
                if xs!=BODY: need.setdefault(g,set()).update(xs)
        for f in u.f:
            up=[k for k in R if R[k][0]=="shown" and f in u.closure(k[0][0]) and f!=k[0][0]]
            if not up or f=="main" or u.f[f]["pre"].startswith("export"): continue
            Bs=[("rewritten",given[f])] if f in given else []
            if u.able(f):
                N=need.get(f,set()); Bs.append(("signature",u.weak(f,())))
                if N: Bs+=[("all used facts",u.weak(f,N))]+[("one fact less",u.weak(f,N-{x})) for x in sorted(N,key=str)]
            Bs+=[("mutant",m) for m in mutants(u,f,rng,a.mutants)]
            for kind,B in Bs:
                over={f:B}
                if not ck(u.join([over.get(x,u.text0[x]) for x in u.closure(f,over)]))[0]: continue
                new=questions(u,over) if entry(u,f,B)!=entry(u,f) else Q
                row=dict(f=f,kind=kind,kept=0,again=0,again_shown=0,gone=0,new=0,unsafe=0,miss=[],only_today=[])
                old={(k[0],k[1],k[2],Q[k][2]):k for k in up}
                for k,(t,bare,E) in new.items():
                    o=old.get((k[0],k[1],k[2],E))
                    if o is None:
                        if k not in R or Q[k][2]!=E: row["new"]+=1       # a premise that nobody has shown yet
                        continue
                    U=R[o][1]; keep=u.under(k[0][0],t,lambda:u.kept(k[0],U,over)) if U is not None else False
                    ok,why=u.full(k[0],t,over)
                    if keep:
                        row["kept"]+=1
                        if not ok and not u.full(k[0],bare,over)[0]: row["unsafe"]+=1     # refused without the question as well: a matter of the record of safety
                        elif not ok:
                            hold={g:x if x==BODY else frozenset(y for y in x if all(u.holds(g,y,over,sh) for sh in u.shapes(u.node_text(k[0])).get(g,()))) for g,x in U.items()}
                            plain=u.under(k[0][0],t,lambda:u.alone(k[0],hold)[0]) and not a.forget
                            row["only_today" if plain else "miss"].append([k[0][0],k[1],k[2],E[1],why])
                    else: row["again"]+=1; row["again_shown"]+=ok
                row["gone"]=len(up)-row["kept"]-row["again"]; row["B"]=B[:1200] if row["miss"] else None; rows.append(row)
        res["rows"]=rows
    return key,res
def main():
    p=argparse.ArgumentParser(); p.add_argument("--swap",action="store_true"); p.add_argument("--mutants",type=int,default=5); p.add_argument("--with",dest="given"); p.add_argument("--forget")
    p.add_argument("cc"); p.add_argument("wd"); p.add_argument("out"); p.add_argument("programs",nargs="+"); a=p.parse_args(); os.makedirs(a.wd,exist_ok=True)
    with Pool(4) as pool: res=dict(pool.imap_unordered(one,[(x,a) for x in a.programs],chunksize=1))
    json.dump(res,open(a.out,"w"),indent=1,ensure_ascii=False); L=[v for v in res.values() if v]; C=[c for v in L for c in v["calls"]]
    full=sum(1 for v in L for g,n in v["entries"].items() for j in range(n) if (w:=[c["answer"] for c in v["calls"] if c["callee"]==g and c["premise"]==j]) and set(w)=={"shown"})
    print("programs",len(L),"refused",len(res)-len(L),"| asserts",sum(v["asserts"] for v in L),"in main or check…",sum(v["in_main"] for v in L),"| entry premises",sum(sum(v["entries"].values()) for v in L),"shown at every call",full,"in functions nobody calls",sum(v["entries"][g] for v in L for g in v["uncalled"]))
    print("premise at a call",len(C),*(f"{w} {sum(c['answer']==w for c in C)}" for w in("shown","left","cannot ask")),"| shown without any fact of a callee",sum(c["answer"]=="shown" and not c["why"] for c in C),"with a whole body",sum(BODY in (c["why"] or {}).values() for c in C))
    if a.swap:
        W=[(k,r) for k,v in res.items() if v for r in v["rows"]]; s=lambda x:sum(len(r[x]) if isinstance(r[x],list) else r[x] for _,r in W)
        print("swaps",len(W),"kept",s("kept"),"again",s("again"),"of these still shown",s("again_shown"),"gone with their assert",s("gone"),"new premises",s("new"),"kept but the program is refused for safety without the question",s("unsafe"),"| MISSES",s("miss"),"| the facts are enough but opening the body does not show it",s("only_today"))
        for k,r in [x for x in W if x[1]["miss"]][:8]: print("  MISS",k,r["f"],r["kind"],r["miss"][0])
if __name__=="__main__": main()
