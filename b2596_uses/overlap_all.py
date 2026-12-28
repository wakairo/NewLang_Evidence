#!/usr/bin/env python3
"""Every pair of places of Track F's overlap.py and ownoverlap.py (Evidence claude/project-thread-rtu8lt, f2557/ and
f2598/), as a call f -> g instead of a recursion. The two arguments always share the leaf that the new implementation
of g writes and then divides by, so the record must never leave f alone. With --audit the summary of the compiler
(--audit-summaries, PR 2602) must also need the two parameters apart whenever g alone passes and f is refused.
usage: overlap_all.py [--audit] NEWLANGC WORKDIR DIR_WITH_THE_TWO_TOOLS"""
import sys,re,json,subprocess,itertools,collections,os
audit="--audit" in sys.argv; CC,WD,F=[a for a in sys.argv[1:] if a!="--audit"]; os.makedirs(WD,exist_ok=True)
sys.path.insert(0,F); sys.argv=["x",CC,"h"]
import overlap as O, ownoverlap as W
from multiprocessing import Pool
from uses import *
def plain():
    for root in O.ROOT:
        P=O.args(root)
        for A,B in itertools.product(P,P):
            for la in O.reach(*A):
                for lb in O.reach(*B):
                    if la[0]!=lb[0]: continue
                    def g(mode): return re.search(r'fn h\(.*\n',O.text(root,A,B,la,lb,mode))[0].strip().replace("fn h(","fn g(",1)
                    a,b=g("good"),g("bad"); a1,x1=O.actual(A,'z'); a2,x2=O.actual(B,'z')
                    yield "plain",str((root,A,B,la[1],lb[1])),O.DECL,a,b,f"fn f(z: ref<write,{root}>) -> usize {{ {a1}{a2}g({x1}, {x2}) }}"
def owners():
    for root in W.ROOT:
        P=W.inner(root)
        for pa,ta in P:
            if not W.owner(ta) or W.arr(ta): continue
            for pb,tb in P:
                if W.owner(tb) and not W.arr(tb): continue
                for kind in ([] if W.owner(tb) else ['ref'])+(['span'] if W.arr(tb) and not W.owner(W.arr(tb)[0]) else []):
                    for la,u in W.inner(ta):
                        if u!='usize' or (pa+la)[:len(pb)]!=pb: continue
                        B=(pb,tb,kind); lb=(pa+la)[len(pb):]; r=[]
                        for on in(0,1):
                            t=W.text(root,pa,ta,B,la,lb,on,False); m=re.search(r'fn f\(.*\n',t)[0].strip()
                            m,k=re.subn(r', n: usize\) -> unit',') -> unit',m); m,k2=re.subn(r'if \(n == usize\(0\)\) \{ unit \} else \{ f\(a, b, n - usize\(1\)\) \} \}$','unit }',m); assert k==k2==1,m
                            r.append(m.replace("fn f(","fn g(",1))
                        c=re.search(r'fn g\(.*\n',t)[0].strip().replace("fn g(","fn f(",1); c,k=re.subn(r'\bf\(([^()]*(?:\([^()]*\))?[^()]*), usize\(2\)\)',r'g(\1)',c); assert k==1,c
                        yield "owner",str((root,pa,ta,B,la)),W.D,r[0],r[1],c
def told(src):
    p=f"{WD}/a{os.getpid()}.nl"; open(p,"w").write(src)
    for l in subprocess.run([CC,"--audit-summaries",p],capture_output=True,text=True).stdout.split("\n"):
        if l.startswith('{"function":"g"'): return json.loads(l)
def one(j):
    kind,name,D,a,b,f=j; ck=Checker(CC,WD); s=D+a+"\n"+f+"\n"
    if not ck(s)[0]: return kind,"the first program is refused: "+re.sub(r'.*\[(.*?)\].*',r'\1',ck(s)[1]),None,name
    u=Uses(s,ck); over={"g":b}; alone=ck(D+b)[0]; omit=u.survives(("f",()),over); ok=ck(u.join([over.get(n,t) for n,t in u.text0.items()]))[0]
    if ok: return kind,"TODAY PASSES",None,name+"\n"+D+b+"\n"+f
    r="g alone is refused too" if not alone else "MISS" if omit else "done again"
    how=None
    if audit and alone:
        x=told(D+b+"\n"+f.replace(f[f.index("{"):],"{ "+("unit" if "-> unit" in f else "usize(0)")+" }"))
        how="no summary: "+str(x and x["unused"]) if not x or x["unused"] else x["holds"]
    return kind,r,how,name
if __name__=="__main__":
    J=list(plain())+list(owners()); c=collections.Counter(); bad=0
    with Pool(4) as p:
        for kind,r,how,name in p.imap_unordered(one,J,chunksize=8):
            c[kind,r,how or ""]+=1
            if r in("MISS","TODAY PASSES") or how=="always":
                bad+=1
                if bad<4: print("<==",kind,r,how,name)
    print("pairs",len(J))
    for k,v in sorted(c.items()): print(v,*k,sep=" | ")
