#!/usr/bin/env python3
"""The facts in the summaries of the compiler (`--audit-summaries`, PR 2602) next to those that callers use.

usage: product.py NEWLANGC WORKDIR OUT.json program.nl ...

1. Each fact that uses.py can state is asked both ways: does the summary have it, and does the check of today show it?
2. Each caller is checked with every callee reduced to what its summary says (written as a weak implementation in Pank).
   A callee without a summary, or whose places may overlap where the summary holds only `apart`, keeps its body.
3. For a caller that needs more than the summaries, the kinds of the missing facts are counted.
Beyond the kinds of uses.py a summary can say which variants a result never has: `not PATH VARIANT`."""
import sys,json,re,subprocess,os,collections
from multiprocessing import Pool
from uses import *
class P(Uses):
    def valp(s,t,path):
        t=t.strip(); no={a[2] for a in s.S if a[0]=="not" and a[1]==path}
        if not no: return super().valp(t,path)
        g=re.fullmatch(r'(\w+)<(.*)>',t)
        if t.startswith("Option<"): return f"{t}::None" if "Some" in no else f"{t}::Some({s.valp(g[2],path+'/Some.0')})"
        if t.startswith("Result<"):
            a,b=split(g[2]); return f"{t}::Err({s.valp(b,path+'/Err.0')})" if "Ok" in no else f"{t}::Ok({s.valp(a,path+'/Ok.0')})"
        if t=="bool": return "true" if "false" in no else "false"
        keep=s.su[t]; s.su[t]=[v for v in keep if v[0] not in no]
        try: return super().valp(t,path)
        finally: s.su[t]=keep
    def variants(s,t):
        return ["None","Some"] if t.startswith("Option<") else ["Ok","Err"] if t.startswith("Result<") else [v[0] for v in s.su[t]]
    def told(s):
        """The summaries, each as a set of facts; a string instead says why there is none."""
        p=f"{s.check.wd}/s{os.getpid()}.nl"; open(p,"w").write(s.src); s.sum={}; s.apart={}; s.odd=[]
        for l in subprocess.run([s.check.cc,"--audit-summaries",p],capture_output=True,text=True,timeout=300).stdout.split("\n"):
            if not l.startswith('{"function"'): continue
            x=json.loads(l); n=x["function"]
            if n not in s.f: continue
            s.apart[n]=x["holds"]=="apart"
            if x["unused"]: s.sum[n]=x["unused"]; continue
            if not x["collected"] or not x["effects_known"]: s.sum[n]="effects not known"; continue
            F=set(); far=lambda a,b: a[:len(b)]!=b and b[:len(a)]!=a
            E=[(e["parameter"],[] if e["place"]=="." else [w for w in re.split(r'\.|(?=\[)|(?=\?)',e["place"]) if w],e["kind"]) for e in x["effects"]]
            for kind,place in s.frame(n):
                q,*fs=place.split("@")
                if all(p!=q or far(w,fs) or kind=="keep" and k=="Change" and len(w)>len(fs) for p,w,k in E): F.add((kind,place))
            lv=dict(s.leaves(s.f[n]["ret"]))
            for r in x["relations"]:
                path="" if r["place"]=="." else "".join("/"+w[1:]+".0" if w[0]=="?" else "@"+w for w in re.split(r'\.|(?=\[)|(?=\?)',r["place"]) if w)
                t=lv.get(path)
                if "from" in r and t:
                    if r["from"]>0: F.add(("lo",path,r["from"]+least(t)))
                    if r["to"]+least(t)<most(t): F.add(("hi",path,r["to"]+least(t)))
                elif "from" in r and s.kind(n,path)=="bool": F.add(("not",path,"false" if r["from"] else "true"))
                if t:
                    for p in r.get("at_most",[])+[r.get("entry_value_of")]: p and F.add(("le",path,p))
                    for p in r.get("at_least",[])+[r.get("entry_value_of")]: p and F.add(("ge",path,p))
                elif "entry_value_of" in r: s.odd.append((n,"entry value of "+str(s.kind(n,path))))
                vs=None
                if "variant" in r or "absent_variants" in r: vs=s.variants(s.kind(n,path))
                if "variant" in r: F|={("not",path,v) for i,v in enumerate(vs) if i!=r["variant"]-1}
                if "absent_variants" in r: F|={("not",path,v) for i,v in enumerate(vs) if r["absent_variants"]>>i&1}
            s.sum[n]=frozenset(F)
    def kind(s,n,path):
        t=s.f[n]["ret"].strip()
        for w in re.findall(r'@\w+|/\w+\.0',path):
            g=re.fullmatch(r'(\w+)<(.*)>',t)
            if w[0]=="@": t=dict(s.st[t])[w[1:]]
            elif t.startswith("Option<"): t=g[2]
            elif t.startswith("Result<"): t=split(g[2])[w[1]=="E"]
            else: t=[x[0] for n2,k,x in s.su[t] if n2==w[1:-2]][0]
            t=t.strip()
        return t
    def implied(s,n,a,S):
        """a follows from the summary: a constant bound also from a tighter one."""
        if a in S: return True
        if a[0]=="hi": return any(b[0]=="hi" and b[1]==a[1] and b[2]<=a[2] for b in S)
        if a[0]=="lo": return any(b[0]=="lo" and b[1]==a[1] and b[2]>=a[2] for b in S)
        return False
def sort(a): return a[0]+(" len" if a[0] in("le","ge") and str(a[2]).startswith("len(") else "")+(" part" if a[0] in("le","ge","hi","lo") and a[1] else "")
def one(job):
    path,cc,wd=job; ck=Checker(cc,wd); u=P(open(path).read(),ck); key="/".join(path.split("/")[-2:])[:-3]
    if not ck(u.src)[0]: return key,None
    u.told(); has=collections.Counter(); only_today=[]; only_sum=[]; none=collections.Counter()
    for n in u.f:
        S=u.sum.get(n,"no line")
        if isinstance(S,str): none[S]+=1; continue
        T=u.facts(n)
        for a in T: (has.update(["both "+sort(a)]) if u.implied(n,a,S) else (has.update(["today only "+sort(a)]),only_today.append((n,a))))
        for a in S:
            if a[0]=="not": has["summary only "+a[0]]+=1; continue
            if u.implied(n,a,T) or u.holds(n,a): continue
            has["summary only "+sort(a)]+=1; only_sum.append((n,a))
    rows=[]
    for x in u.nodes():
        cs=[c for c in u.calls[x[0]] if c!=x[0]]
        if not cs: continue
        far=u.overlapping(x); sh=u.shapes(u.node_text(x)); U={}; why={}
        for c in cs:
            S=u.sum.get(c,"no line")
            if isinstance(S,str): U[c]=BODY; why[c]=S
            elif u.apart[c] and (c in far or any(sh.get(c,()))): U[c]=BODY; why[c]="may overlap"
            else:
                try: u.weak(c,S); U[c]=S
                except No as e: U[c]=BODY; why[c]="the tool cannot write it"
        ok=u.alone(x,U); R=u.record(x); miss={}
        for c,F in (R or {}).items():
            if c in why: continue
            miss[c]="BODY" if F==BODY else sorted({sort(a) for a in F if not u.implied(c,a,U[c])})
        rows.append(dict(f=x[0],shape=x[1],callees=len(cs),body=why,ok=ok[0],error=ok[1],used={c:F if F==BODY else sorted(map(list,F),key=str) for c,F in (R or {}).items()},missing={c:m for c,m in miss.items() if m}))
    return key,dict(functions=len(u.f),none=none,has=has,only_today=only_today,only_summary=only_sum,rows=rows,odd=u.odd)
if __name__=="__main__":
    cc,wd,out,*ps=sys.argv[1:]; os.makedirs(wd,exist_ok=True)
    with Pool(4) as p: res=dict(p.imap_unordered(one,[(x,cc,wd) for x in ps],chunksize=1))
    json.dump(res,open(out,"w"),indent=1,ensure_ascii=False); V=[v for v in res.values() if v]
    print("programs",len(res),"refused",len(res)-len(V),"functions",sum(v["functions"] for v in V))
    for k in("none","has"): print(k,dict(sorted(sum((collections.Counter(v[k]) for v in V),collections.Counter()).items())))
    for k,v in res.items():
        for x in (v or {}).get("only_summary",[])[:3]: print("  only the summary has",k,*x)
    R=[(k,r) for k,v in res.items() if v for r in v["rows"]]; c=collections.Counter()
    for k,r in R: c["passes" if r["ok"] else "refused",("every callee by its summary" if not r["body"] else "some callee keeps its body" if len(r["body"])<r["callees"] else "every callee keeps its body")]+=1
    print("callers",len(R)); [print(" ",n,*k,sep=" | ") for k,n in sorted(c.items())]
    print("why a body",dict(collections.Counter(w for _,r in R for w in r["body"].values())))
    for k,r in R:
        if not r["ok"]: print("  needs more",k,r["f"],r["missing"],r["error"][r["error"].find("["):][:70])
