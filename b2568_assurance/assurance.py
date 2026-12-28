#!/usr/bin/env python3
"""What the compiler has checked in a Pank program, what that leans on, and what a change took away, as one JSON file.

usage: assurance.py --contracts check|assume|unknown [--commit SHA] [--header NEW.h] [--out FILE]
       [--base OLD.nl [--base-contracts ...] [--base-header OLD.h] [--base-record OLD.json]] NEWLANGC WORKDIR NEW.nl
The old version is studied again with the same compiler. If --base-record is given and is not of this source, compiler and
setting, nothing is said about the change. --header is a file with what C has to keep; only its hash is compared.

The compiler is only asked with --check and --audit-summaries; it is not changed, and nothing runs. The form was agreed on in
#2568: a list of items, each with function, line, about, status, basis, premises, changed.

status: static    the compiler accepts it, and still does with every assert that is not among its premises taken out
        runtime   it leans on an assert that is evaluated when the program runs; if it is false the program stops
        external  it leans on what C has to keep
        author    it leans on what the author took on: `unchecked`, or an assert where contracts=assume
        outside   Pank says nothing about it
        expired   the text is the same, but what somebody may have believed it for has changed
        unknown   this tool cannot tell; `basis` says why. It never counts as checked.
An item takes the weakest status of its premises. A premise is an assert that the proof needs: the asserts are taken out one
after another, each time from what is left, and the program with only the needed ones is checked once more at the end."""
import sys,os,re,json,hashlib,argparse,subprocess,time
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","b2596_uses"))
from uses import *
from havoc import blank
from stops import Stops,entry,sites,asked
from product import P as Told
RANK=["static","runtime","external","author","unknown"]
OPS=[("range",r'\b(?:element|subspan|copy_elements|storage_\w+)\s*\('),("arithmetic",r'(?<=\s)[-+*/%](?=\s)|\b(?:[iu](?:8|16|32|64)|usize|isize)\((?!\d+\)|-\d+\))'),
     ("initialized",r'\b(?:try_heap_array|try_allocate\w*|read|replace)\b'),("lifetime",r'\b(?:loan_\w+|ref_from_ptr|array_span|release\w*)\b'),("release",r'\b(?:release\w*|try_heap_array|try_allocate\w*|replace)\b|HeapArray<')]
ALWAYS=[("answer","whether the result is what the program is meant to give"),("stop","whether every loop and recursion ends, how long it takes, and whether the stack and the memory suffice"),
        ("answer","the compiler, the C compiler, the C library and the machine are trusted, not checked")]
def sha(b): return hashlib.sha256(b if isinstance(b,bytes) else b.encode()).hexdigest()
def norm(s): return " ".join(s.split())
class View(Stops,Told):
    """A program, its asserts, and what its proofs need."""
    def __init__(s,src,ck):
        super().__init__(src,ck); s.whole=dict(s.text0); s.A={n:s.asserts(t) for n,t in s.whole.items()}; s.open={}; s.lineof={n:s.src.count("\n",0,f["a"]+len(s.src[f["a"]:])-len(s.src[f["a"]:].lstrip()))+1 for n,f in s.f.items()}
        try: s.told()
        except Exception: s.sum={}
    def quick(s,n):
        """The facts of the compiler's own summary that a caller can also see. Finding every fact by asking takes far longer."""
        F=s.sum.get(n)
        return frozenset(a for a in F if a[0]!="not" and s.holds(n,a)) if isinstance(F,frozenset) else s.facts(n)
    def asserts(s,t):
        b=blank(t); out=[]
        for m in re.finditer(r'(?<![\w@])assert\s*\(',b):
            d=1; j=m.end()
            while d: d+={"(":1,")":-1}.get(b[j],0); j+=1
            out.append((m.start(),j,norm(t[m.end():j-1])))
        return out
    def keep(s,n,ks):
        """The text of n with only the asserts ks."""
        t=s.whole[n]
        for i in range(len(s.A[n])-1,-1,-1):
            if i not in ks: a,z,_=s.A[n][i]; t=t[:a]+"{ unit }"+t[z:]
        return t
    def need(s,node,goal=None):
        """({(function, number of the assert)}, or None where this cannot be told) for the proof of the node, or for one fact of it."""
        k=(node,goal)
        if k in s.open: return s.open[k]
        n=node[0]; every={(x,i) for x in s.closure(n) for i in range(len(s.A[x]))}; s.open[k]=every   # stands for a cycle
        if goal and goal[0]=="same" and s.untouched(n,goal[1],{}): s.open[k]=set(); return set()       # by the text alone
        if goal and not any(s.probes(n,goal,node[1])): return every
        far=s.overlapping(node); cs=[c for c in s.calls[n] if c!=n]; full={c:BODY if c in far or not s.able(c) else s.quick(c) for c in cs}
        ok=lambda ks,U:s.under(n,s.keep(n,ks),lambda:s.alone(node,U,goal)[0])
        ks=set(range(len(s.A[n])))
        if not ok(ks,full): full={c:x if x==BODY else s.facts(c) for c,x in full.items()}
        if not ok(ks,full):
            full={c:BODY for c in cs}
            if not ok(ks,full): return every if goal else None
        for i in sorted(ks):
            if ok(ks-{i},full): ks=ks-{i}
        U=full
        for c in cs:                           # fewer facts of the callees; what is kept passes as a whole after each step
            if c in far or not s.able(c): continue
            if ok(ks,dict(U,**{c:frozenset()})): U=dict(U,**{c:frozenset()}); continue
            if U[c]==BODY: continue
            for a in sorted(U[c],key=lambda a:(ORDER.index(a[0]),str(a))):
                if ok(ks,dict(U,**{c:U[c]-{a}})): U=dict(U,**{c:U[c]-{a}})
        if not ok(ks,U): return every if goal else None
        out={(n,i) for i in ks}; sh=s.shapes(s.node_text(node))
        for c,F in U.items():
            if F==BODY: out|={(x,i) for x in s.closure(c) for i in range(len(s.A[x]))}
            else:
                for a in F:
                    for h in sh.get(c,()): out|=s.need((c,h),a)
        s.open[k]=out; return out
    def why(s,n,ks,i):
        """What the compiler says when one of the needed asserts is gone."""
        r=s.under(n,s.keep(n,ks-{i}),lambda:s.check(s.join([s.text0[x] for x in s.closure(n)]))); m=re.search(r'\[([\w-]+)\]',r[1]); return m[1] if m else None
    def shown(s,n,i):
        """Can the compiler show the assert, in its place or at every call? (text, how many calls, how many shown)"""
        a,z,P=s.A[n][i]; t=s.whole[n]; q=t[:a]+f"if ({P}) {{ unit }} else {STOP}"+t[z:]
        if s.full((n,()),q)[0]: return "in its place",0,0,s.given([((n,sh),q,lambda k,x:(n,k+(k>=i))) for m,sh in s.nodes() if m==n])
        E=entry(s,n); j=next((j for j,(pre,p) in enumerate(E) if norm(p)==P and sum(x.startswith("assert") for x in pre)==i),None)
        if j is None or s.f[n]["pre"].startswith("export"): return None,0,0,None
        c=y=0; Q=[]
        for node in s.nodes():
            for st in sites(s,node[0],n) if n in s.calls[node[0]] else ():
                c+=1; pre,p=E[j]; q=asked(s,node[0],n,st,pre,p); y+=s.full(node,q)[0]; k0=sum(x[0]<st[0] for x in s.A[node[0]])
                Q.append((node,q,lambda k,x,m=node[0],k0=k0,e=i:(m,k) if k<k0 else (n,k-k0) if k<k0+e else (m,k-e)))
        return ("at every call",c,y,s.given(Q)) if c and c==y else (None,c,y,None)
    def given(s,Q):
        """The asserts that the showing leans on, with those that the asking function needs for itself; None if it cannot be told."""
        out=set()
        for node,q,who in Q:
            n=node[0]; keep=s.whole[n],s.A[n],s.text0[n],s.open
            s.whole[n]=s.text0[n]=q; s.A[n]=s.asserts(q); s.open={k:v for k,v in s.open.items() if n not in s.closure(k[0][0])}
            try: g=s.need(node)
            except No: g=None
            finally: s.whole[n],s.A[n],s.text0[n],s.open=keep
            if g is None: return None
            out|={who(k,None) if x==n else (x,k) for x,k in g}
        return out
    def up(s,n):
        """Every function that n can be reached from, nearest first."""
        out=[]; todo=[n]
        while todo:
            x=todo.pop(0)
            for c in s.f:
                if x in s.calls[c] and c not in out and c!=n: out.append(c); todo.append(c)
        return out
def summaries(cc,path):
    out={}
    r=subprocess.run([cc,"--audit-summaries",path],capture_output=True,text=True)
    for l in r.stdout.split("\n"):
        if l.startswith('{"function"'):
            x=json.loads(l); why=x["unused"] or (None if x["collected"] and x["effects_known"] else "not collected")
            pl=lambda p,q:(p+("" if q=="." else q if q[0] in "[?" else "@"+q.replace(".","@")))
            if why: out[x["function"]]=dict(unknown=why); continue
            res=[]
            for t in x["relations"]:
                w=pl("result",t["place"])
                if "from" in t: res.append(dict(place=w,range=[t["from"],t["to"]]))      # in the order of the type: 0 is its least value
                for k,o in(("entry_value_of","=="),("at_most","<="),("at_least",">=")):
                    if k in t: res+=[f"{w} {o} {p}" for p in([t[k]] if k=="entry_value_of" else t[k])]
            out[x["function"]]=dict(holds="always" if x["holds"]=="always" else "where the arguments are apart",may_write=sorted({pl(e["parameter"],e["place"])+(" (exchange)" if e["kind"]=="Exchange" else "") for e in x["effects"]}),result=res)
    return out,r.returncode
PROBE="""fn key(p: ptr<u8>, s: ref<read,LifetimeDomain>) -> u8 { let r = unchecked ref_from_ptr(read, p, s); read(r) }
fn work(n: usize) -> unit { let d = lifetime_domain(); match try_allocate_one<u8>() { None => { finalize_domain(d); }, Some(g) => {
let OneBacking { allocation: a, raw: w } = g; let q = into_slot<u8>(w); let p = loan_read(d) { |s| initialize(q, u8(1), s) };
let e = lifetime_domain(); match try_allocate_one<u8>() { None => {}, Some(h) => { let OneBacking { allocation: b, raw: v } = h;
let t = into_slot<u8>(v); let o = loan_read(e) { |s| initialize(t, u8(2), s) }; let c = if (n < usize(2)) { p } else { o };
let x = loan_read(d) { |s| key(c, s) }; let y = loan_exclusive_read(e) { |z| destroy(o, z) }; deallocate(b, erase_slot<u8>(y)); }, };
finalize_domain(e); let z = loan_exclusive_read(d) { |z| destroy(p, z) }; finalize_domain(d); deallocate(a, erase_slot<u8>(z)); }, } }
fn main() -> unit { work(usize(1)); work(usize(3)); unit }
"""
RELY=re.compile(r"^/\* unchecked (\d+):(\d+): (?:the author vouches for the target|the call at (\d+):(\d+) relies on it) \*/$",re.M)
def record(cc,src,wd):
    """What the C names as not proved: ({number of the `unchecked` in the text: [where a call relies on it]}, or None without C)."""
    f=os.path.join(wd,f"record-{os.getpid()}.nl"); g=f[:-3]+"-out"; open(f,"w").write(src)
    try:
        q=subprocess.run([cc,f],capture_output=True,text=True); c=q.stdout
        if q.returncode:
            q=subprocess.run([cc,"--emit-c-library",g,f],capture_output=True,text=True); c=open(g+".c").read() if not q.returncode and os.path.exists(g+".c") else None
    finally:
        for x in [f]+[g+e for e in(".c",".h","_extern.c")]:
            if os.path.exists(x): os.remove(x)
    if c is None: return None
    b=src.encode(); L=[0]
    for l in b.split(b"\n"): L.append(L[-1]+len(l)+1)
    at=lambda l,k:len(b[:L[int(l)-1]+int(k)-1].decode()); U=[m.start() for m in re.finditer(r'\bunchecked\b',blank(src))]; out={}
    for l,k,l2,k2 in RELY.findall(c):
        if at(l,k) not in U: return None
        x=out.setdefault(U.index(at(l,k)),[])
        if l2: x.append(at(l2,k2))
    return out
def promises(u,cc,wd,P,D):
    """Marks each `unchecked` of a body: does a call rely on it? Gives {function: {`unchecked`: [line of a call]}}."""
    U=[m.start() for m in re.finditer(r'\bunchecked\b',u.b)]; F=sorted((f["a"],n) for n,f in u.f.items()); own=lambda a:[n for x,n in F if x<=a][-1:]
    end=lambda n:u.f[n]["a"]+len(u.src[u.f[n]["a"]:])-len(u.src[u.f[n]["a"]:].lstrip())+len(u.whole[n].lstrip()); K={}; seen={}
    for i,a in enumerate(U):
        n=own(a)
        if n and a<end(n[0]): seen[n[0]]=seen.get(n[0],0)+1; K[i]=f"{n[0]}: unchecked #{seen[n[0]]}"
    out={n:{} for n in u.f}
    if not K: return out
    rec=record(cc,u.src,wd) if D["accepted"] else None
    if rec is not None and not record(cc,PROBE,wd): rec=None                 # a compiler that names nothing has not proved anything
    if rec is not None and any(i not in K for i in rec): rec=None
    if rec is None:
        D["unknown"].append("which calls rely on an `unchecked` is not told by this compiler: every function that can reach one counts as relying on it")
        for k in K.values():
            for n in u.up(P[k]["function"]): out[n][k]=[]
        return out
    bare=record(cc,u.join([u.keep(n,()) for n in u.f]),wd) if any(u.A.values()) else rec
    first={n for n in u.f if n=="main" or u.f[n]["pre"].startswith("export")}; run=set().union(*(u.closure(n) for n in first)) if first else set()
    for i,k in K.items():
        p=P[k]; f=p["function"]
        if i in rec:
            p["calls_that_rely"]=[]
            for a in rec[i]:
                n=own(a)[0]; l=u.src.count("\n",0,a)+1; p["calls_that_rely"].append([n,l])
                if n!=f or k not in out[n]: out[n].setdefault(k,[]).append(l)
        elif f not in run: p["note"]="no call reaches it from main or C"
        elif bare is not None and i not in bare: p["status"]="static"; p["note"]="the compiler proves it at every call, also without any assert"
        else: p["note"]="the compiler proves it at every call; whether an assert is needed for that is not told"
    return out
def fix_ranges(u,S):
    """A range is told in the order of the type; give the numbers themselves."""
    for n,x in S.items():
        if n not in u.f or "result" not in x: continue
        try: lv=dict(u.leaves(u.f[n]["ret"]))
        except No: lv={}
        out=[]
        for r in x["result"]:
            if isinstance(r,str): out.append(r); continue
            q=r["place"][6:]; q=re.sub(r'\?(\w+)',r'/\1.0',q); t=lv.get(q); lo,hi=r["range"]
            if t: out.append(f"{r['place']} in {lo+least(t)} .. {hi+least(t)}")
            elif u.f[n]["ret"]=="bool" and not q: out.append("result is "+("true" if lo else "false"))
        x["result"]=out
def study(path,cc,ck,contracts,wd):
    """The items of one program, and what is needed to compare it with another."""
    raw=open(path,"rb").read(); src=raw.decode(); r=subprocess.run([cc,"--errors=some","--check",path],capture_output=True,text=True)
    D=dict(sha256=sha(raw),accepted=r.returncode==0,items=[],premises={},functions={},unknown=[])
    if not D["accepted"]:
        D["diagnostics"]=[l.replace(path+":","") for l in (r.stdout+r.stderr).split("\n") if "error(" in l]
    try: u=View(src,ck)
    except Exception as e: D["unknown"].append(f"the tool cannot read the program ({type(e).__name__}: {e})"); D["items"].append(dict(function=None,line=None,about=None,status="unknown",basis="the tool cannot read the program",premises=[])); return D,None
    n2=lambda n,a:u.lineof[n]+u.whole[n].count("\n",0,a)
    S,_=summaries(cc,path); fix_ranges(u,S); weak="runtime" if contracts=="check" else "author" if contracts=="assume" else "unknown"
    if contracts=="unknown": D["unknown"].append("the build setting --contracts is not given: a false assert may stop the program, or be undefined")
    if D["accepted"] and src!=u.src and not ck(u.src)[0]: D["unknown"].append("the tool's own reading of the program is refused")
    P=D["premises"]; needs={}
    for n in u.f:
        for i,(a,z,t) in enumerate(u.A[n]):
            same=sum(x[2]==t for x in u.A[n][:i]); P[f"{n}: assert({t})"+(f" #{same+1}" if same else "")]=dict(kind="assert",function=n,line=n2(n,a),status=weak,index=i)
    name={(p["function"],p["index"]):k for k,p in P.items()}
    for m in re.finditer(r'^[ \t]*unchecked\s+extern\(c[^)]*\)\s*fn\s+(\w+)[^;]*;',u.b,re.M):
        P["extern "+m[1]]=dict(kind="unchecked extern(c)",function=m[1],line=u.src.count("\n",0,m.start(1))+1,status="author",text=norm(u.src[m.start():m.end()]))
    for n,f in u.f.items():
        for j,m in enumerate(re.finditer(r'\bunchecked\b',blank(u.whole[n]))):
            e=u.whole[n].find(";",m.start()); P[f"{n}: unchecked #{j+1}"]=dict(kind="unchecked",function=n,line=n2(n,m.start()),status="author",text=norm(u.whole[n][m.start():e if e>0 else None])[:160])
        if f["pre"].startswith("export"):
            for q in split(u.src[f["a"]:f["o"]].split("(",2)[2].rsplit("->",1)[0].rsplit(")",1)[0]):
                if re.search(r'\b(span|ref|cstr|Option)\b',q): P[f"{n}: C gives {norm(q)}"]=dict(kind="call from C",function=n,line=u.lineof[n],status="external",text="C gives storage that is alive, initialized and long enough for the whole call (spec 31.1). NULL, overlap and size are checked at the entry, also with contracts=assume.")
    ext={n:sorted(k for k,p in P.items() if p["kind"]=="call from C" and n in u.closure(p["function"])) for n in u.f}
    final=None
    if D["accepted"]:
        for n in u.f:
            got=set(); 
            for node in [x for x in u.nodes() if x[0]==n]:
                try: g=u.need(node)
                except No as e: g=None
                got=None if g is None or got is None else got|g
            needs[n]=got
        D_all=set().union(*(g for g in needs.values() if g is not None)); unk=[n for n,g in needs.items() if g is None]
        final=ck(u.join([u.keep(n,{i for i in range(len(u.A[n])) if (n,i) in D_all or n in unk}) for n in u.f]))[0]
        if not final: D["unknown"].append("the program with only the needed asserts is refused: the asserts are not told apart"); needs={n:{(x,i) for x in u.closure(n) for i in range(len(u.A[x]))} for n in u.f}
    D["checked_with_only_the_premises"]=final
    # A shown assert cannot be the first that fails. It passes on what its showing leans on.
    for k,p in P.items():
        if p["kind"]=="assert":
            w,c,y,g=u.shown(p["function"],p["index"]) if D["accepted"] else (None,0,0,None); p.update(shown=w,calls=c,calls_shown=y,shown_given=sorted(name[x] for x in g) if g is not None else None)
    def lean(ks,seen=()):
        """Of these premises, those that are left when each shown assert is replaced by what its showing leans on."""
        out=set()
        for k in ks:
            q=P[k]
            if q["kind"]!="assert" or not q["shown"] or q["shown_given"] is None: out.add(k)
            elif k not in seen: out|=lean([x for x in q["shown_given"] if x!=k],seen+(k,))
        return out
    rely=promises(u,cc,wd,P,D)
    for n,f in u.f.items():
        t=u.whole[n]; b=blank(t); L=[u.lineof[n],u.lineof[n]+t.count("\n")]; g=needs.get(n); own={i for x,i in g or () if x==n}
        D["functions"][n]=dict(line=L,sha256=sha(norm(t)),calls=u.calls[n],called_by=[c for c in u.f if n in u.calls[c]],from_c=f["pre"].startswith("export"),**S.get(n,dict(unknown="no summary")))
        pre=[name[x] for x in sorted(g or ())]+[k for k,p in P.items() if p["kind"]=="unchecked" and p["function"]==n and p["status"]!="static"]+[k for k in rely[n] if P[k]["function"]!=n]+["extern "+x for x in set(re.findall(r'(\w+)\s*\(',b)) if "extern "+x in P]
        says={}
        for i in sorted(own):
            c=u.why(n,own,i); says[name[n,i]]=c; P[name[n,i]].setdefault("without_it",c)
        for k,ls in rely[n].items():
            if P[k]["function"]!=n: D["items"].append(dict(function=n,line=sorted({x for x in ls})[:1]*2 or L,about="boundary",status="author" if D["accepted"] else "unknown",text=f"relies on {k}"+(f", by {len(ls)} calls: lines "+", ".join(map(str,sorted(set(ls)))) if ls else ""),relies_on=k,basis="the compiler does not prove the promise at these calls" if ls else "a call can reach the `unchecked`",premises=[k],also_under=[]))
        for about,rx in OPS+[("alias",None)]:
            k=len(re.findall(rx,b[b.index("{"):])) if rx else sum(1 for _,y in f["params"] if re.match(r'(ref|span)<',y))
            if not k or about=="alias" and k<2: continue
            if not D["accepted"]: st,why="unknown","the program is refused; what the compiler did not reach is not known"
            elif g is None: st,why="unknown","the function does not pass by itself in this tool"
            else:
                left=sorted(lean(pre)); st=max([P[x]["status"] for x in left],key=RANK.index,default="static")
                why="the compiler accepts the function"+(", also without any assert of the program" if not pre else ", and shows every assert that it needs" if not left else "; the tool does not tell which of these operations need the premises")
            D["items"].append(dict(function=n,line=L,about=about,operations=k if rx else None,status=st,basis=why,premises=left if D["accepted"] and g is not None else [],also_under=ext[n]))
    for k,p in list(P.items()):
        if p["kind"]=="assert":
            n,i=p["function"],p["index"]; w,c,y=p["shown"],p["calls"],p["calls_shown"]; p["needed_by"]=[m for m,g in needs.items() if g and (n,i) in g]; left=sorted(lean([k]))
            D["items"].append(dict(function=n,line=[p["line"]]*2,about="stop",status=("static" if not left else weak) if D["accepted"] else "unknown",text=k.split(": ",1)[1],basis=f"the compiler shows it {w}"+(", leaning on the premises" if left else "") if w else "not shown by the compiler"+(f": {y} of {c} calls" if c else "")+". Whether it is always true is a judgment about the callers",premises=left,also_under=ext[n]))
        elif p["kind"]=="call from C": D["items"].append(dict(function=p["function"],line=[p["line"]]*2,about="boundary",status="external",text=k.split(": ",1)[1],basis=p["text"],premises=[k],also_under=[]))
        else: D["items"].append(dict(function=p["function"],line=[p["line"]]*2,about="boundary",status=p["status"],text=p["text"]+(f" [{p['note']}]" if "note" in p else ""),basis="the compiler shows it" if p["status"]=="static" else "the author took it on (`unchecked`)",premises=[k],also_under=[]))
    left={n:[k for k,p in P.items() if p["kind"]=="assert" and p["function"]==n and not p["shown"]] for n in u.f}
    for n in u.f:      # a shown assert can only fail after one that is not shown has failed
        D["functions"][n]["may_stop"]=dict(own=left[n],in_calls=[k for c in u.closure(n) if c!=n for k in left[c]],entry_check=u.f[n]["pre"].startswith("export")) if D["accepted"] else "unknown"
        b=blank(u.whole[n])
        for m in re.finditer(r'\b[iu](?:8|16|32)\((?:[^()]|\([^()]*\))*%(?:[^()]|\([^()]*\))*\)',b): D["items"].append(dict(function=n,line=[n2(n,m.start())]*2,about="answer",status="outside",text=norm(m[0]),basis="digits are cut off on purpose; that the number fits is not checked",premises=[],also_under=[]))
    for about,why in ALWAYS: D["items"].append(dict(function=None,line=None,about=about,status="outside",basis=why,premises=[],also_under=[]))
    return D,u
def compare(D,u,O,v,ck,header):
    """Marks what the change touched. Only texts are compared here; the compiler has checked the whole new program."""
    N,B=D["functions"],O["functions"]; new=[n for n in N if n not in B]; gone=[n for n in B if n not in N]; diff=[n for n in N if n in B and N[n]["sha256"]!=B[n]["sha256"]]; C=set(new+diff+gone); same=[n for n in N if n not in C]
    decl=norm(u.base if u else "")!=norm(v.base if v else "")
    if not u or not v: D["change"]=dict(unknown="one of the two programs cannot be read"); return
    old={k:p for k,p in O["premises"].items()}; reach={n:set(u.closure(n)) for n in u.f}
    for x in D["items"]:
        n=x["function"]
        if n is None: x["changed"]="unknown"; continue
        if x["status"]=="external" and header!="same" and any(p in old for p in x["premises"]):
            x["was"]=x["status"]; x["status"]="expired" if header=="changed" else "unknown"; x["basis"]+=". The file with what C has to keep "+("changed" if header=="changed" else "is not given for both versions")
        x["changed"]="body" if n in C else "callee" if n in reach and reach[n]&C else "no"
        if n not in u.f: continue
        near=[c for c in N[n]["called_by"] if c in C]+[c for c in N[n]["calls"] if c in C]; before=set().union(*(set(u.closure(c)) for c in [n]+u.up(n)))&C
        loose=[p for p in x["premises"] if p in D["premises"] and D["premises"][p]["kind"]=="assert" and not D["premises"][p].get("shown")]
        about_stop=x["about"]=="stop" and x["status"] not in("static","unknown") and not x["basis"].startswith("the compiler shows it") or x["about"]=="answer" or x["status"]=="author" and loose
        if about_stop and (before or decl) and (x["about"]!="stop" or any(p in old for p in x["premises"])) and x["status"]!="unknown":
            if x["status"]!="outside": x["was"]=x["status"]; x["status"]="expired"
            if x["about"]=="stop" and any(old.get(p,{}).get("shown") for p in x["premises"]): x["shown_before"]=True     # the compiler showed it in the base, and cannot now
            x["look_at"]=dict(changed_next_to_it=near,changed_before_it=sorted(before-set(near)),callers=u.up(n)); x["basis"]+=". The text is the same, but functions that run before it changed" if n not in C else ". Its function changed"
    had={(x["function"],x["relies_on"]) for x in O["items"] if "relies_on" in x}
    for x in D["items"]:
        if "relies_on" in x: x["new"]=(x["function"],x["relies_on"]) not in had
    st=lambda E:{(x["function"],x["about"]):x for x in E["items"] if x["about"] not in("stop","answer","boundary") and x["function"]}
    a,b=st(O),st(D); val=lambda x:x.get("was",x["status"])
    weaker=[dict(function=k[0],about=k[1],before=val(a[k]),now=val(b[k]),premises_added=[p for p in b[k]["premises"] if p not in a[k]["premises"]]) for k in b if k in a and (RANK.index(val(b[k]))>RANK.index(val(a[k])) or set(b[k]["premises"])-set(a[k]["premises"]))] if D["accepted"] and O["accepted"] else []
    if D["accepted"] and O["accepted"]: weaker+=[dict(premise=k,function=p["function"],before=old[k]["status"],now=p["status"]) for k,p in D["premises"].items() if k in old and RANK.index(p["status"])>RANK.index(old[k]["status"])]
    told=lambda x:{k:x.get(k) for k in("holds","may_write","result","unknown")}
    reuse=None
    if D["accepted"] and O["accepted"] and not decl and not gone and all(v.f[n]["params"]==u.f[n]["params"] and v.f[n]["ret"]==u.f[n]["ret"] for n in diff):
        try:
            w=Uses(v.src+"\n"+"\n".join(u.whole[n] for n in new),ck); over={n:u.whole[n] for n in diff}; reuse=[n for n in same if all(w.survives(x,over) for x in w.nodes() if x[0]==n)]
        except Exception as e: reuse=None; D["unknown"].append(f"which proofs could be used again is not known ({type(e).__name__})")
    if reuse is None and D["accepted"] and O["accepted"]: D["unknown"].append("which proofs could be used again is not told: a signature or a declaration changed, or a function is gone")
    D["change"]=dict(base_sha256=O["sha256"],changed=diff,added=new,removed=gone,same=same,declarations_changed=decl,
        promises_of_c=header,expired=dict(items=sum(x["status"]=="expired" for x in D["items"]),of=len(D["items"]),next_to_a_change=sum(x["status"]=="expired" and bool(x.get("look_at",{}).get("changed_next_to_it")) for x in D["items"])),
        premises_added=[p for p in D["premises"] if p not in old],premises_removed=[p for p in old if p not in D["premises"]],weaker=weaker,
        summary_changed=[n for n in same+diff if told(N[n])!=told(B[n])],
        scope=dict(lines=dict(all=sum(f["line"][1]-f["line"][0]+1 for f in N.values()),changed=sum(N[n]["line"][1]-N[n]["line"][0]+1 for n in diff+new)),
            compiler_checked="every function" if D["accepted"] else "not finished: refused",proofs_that_could_be_used_again=reuse,
            same_and_safety_without_open_premises=[n for n in same if D["accepted"] and all(x["status"] in("static","runtime") for x in D["items"] if x["function"]==n and x["about"] not in("stop","answer","boundary"))],
            same_with_an_expired_item=sorted({x["function"] for x in D["items"] if x["status"]=="expired" and x["function"] in same})))
def main():
    p=argparse.ArgumentParser(); p.add_argument("--contracts",default="unknown",choices=["check","assume","unknown"]); p.add_argument("--base"); p.add_argument("--base-contracts",choices=["check","assume","unknown"]); p.add_argument("--header"); p.add_argument("--base-header"); p.add_argument("--base-record"); p.add_argument("--commit"); T=time.time(); p.add_argument("--out"); p.add_argument("cc"); p.add_argument("wd"); p.add_argument("new"); a=p.parse_args()
    ck=Checker(a.cc,a.wd); memo=os.path.join(a.wd,"asked-"+sha(open(a.cc,"rb").read())[:16]+".json")     # answers of this very compiler
    early=os.path.exists(memo)
    if early: ck.memo=json.load(open(memo))
    D,u=study(a.new,a.cc,ck,a.contracts,a.wd)
    h=lambda f:sha(open(f,"rb").read()) if f else None; cs=sha(open(a.cc,"rb").read()); old_c=a.base_contracts or a.contracts; bad=None
    if a.base and a.base_record:
        try: w=json.load(open(a.base_record))["subject"]; bad=[x for x,y,z in(("source",w["sha256"],h(a.base)),("compiler",w["compiler"]["sha256"],cs),("setting",w["contracts"],old_c)) if y!=z]
        except Exception as e: bad=[f"record ({type(e).__name__})"]
    if a.base and not bad:
        O,v=study(a.base,a.cc,ck,old_c,a.wd); compare(D,u,O,v,ck,"same" if h(a.header)==h(a.base_header) and (a.header or not a.base_header) else "changed" if a.header and a.base_header else "unknown"); D["change"]["base_contracts"]=old_c
        if not a.header: D["change"]["promises_of_c"]="not given"; D["unknown"].append("the file with what C has to keep is not given: whether it changed is not told")
    else:
        for x in D["items"]: x["changed"]="unknown"
        D["change"]=dict(unknown="no base version" if not a.base else "the old record is of another "+", ".join(bad))
    json.dump({k:v for k,v in ck.memo.items() if not re.match(r"TIMEOUT|exit",v[1])},open(memo+str(os.getpid()),"w")); os.replace(memo+str(os.getpid()),memo)
    for q in D["premises"].values(): q.pop("index",None)
    here=os.path.dirname(os.path.abspath(__file__))
    head=dict(format="pank-assurance/0",subject=dict(source=os.path.basename(a.new),sha256=D.pop("sha256"),accepted=D.pop("accepted"),contracts=a.contracts,promises_of_c_sha256=h(a.header),compiler=dict(commit=a.commit or "unknown",sha256=cs,version=subprocess.run([a.cc,"--version"],capture_output=True,text=True).stdout.strip()),base_sha256=D["change"].get("base_sha256"),base_promises_of_c_sha256=h(a.base_header),seconds=round(time.time()-T,1),compiler_runs=ck.runs,answers_of_an_earlier_run_used=early,tool_sha256=sha("".join(open(os.path.join(here,f)).read() for f in("assurance.py","../b2596_uses/uses.py","../b2596_uses/stops.py","../b2596_uses/havoc.py")))))
    j=lambda x:json.dumps(x,ensure_ascii=False); part=lambda x:"[\n"+",\n".join("  "+j(y) for y in x)+"]" if isinstance(x,list) and x and isinstance(x[0],dict) else "{\n"+",\n".join("  "+j(k)+": "+j(y) for k,y in x.items())+"}" if isinstance(x,dict) and x else j(x)
    t="{\n"+",\n".join(" "+j(k)+": "+part(x) for k,x in {**head,**D}.items())+"}"
    open(a.out,"w").write(t+"\n") if a.out else print(t)
if __name__=="__main__": main()
