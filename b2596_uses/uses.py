#!/usr/bin/env python3
"""Which facts of its callees does a caller use, and does the caller survive a new callee?

The record of a caller F is found by checking F alone, with every callee replaced by the weakest
implementation that its signature allows. If F passes, F used nothing. Otherwise facts are put back,
and every fact that is not needed is taken out again. The compiler is not changed: a weak callee is
written in Pank, and its unknown values come from `unchecked extern(c)` functions.

A fact is a tuple. Its first word is its kind:
  keep PLACE        the call does not exchange the heap array in this place
  same PLACE        the call does not write this place
  hi|lo LEAF K      a number of the result is at most | at least the constant K
  le|ge LEAF TERM   a number of the result is at most | at least a parameter or the length of a span
A node is a function with a shape: which of its ref parameters are given the same place. A body that is
safe for two places need not be safe for one, so each shape that a call uses has a record of its own.
A call whose places may overlap in another way (a struct and its field, two elements, two names of one
place, a place that cannot be followed) counts as BODY: only the whole body tells whether it is safe there.
BODY instead of a set of facts: the facts above are not enough, so F depends on the whole body.
"""
import re,subprocess,os,threading,hashlib
from havoc import Prog,No,split,close,INT
ORDER=("same","keep","ge","lo","le","hi")
BODY="BODY"
STOP="{ let hv_z = hv_u8() - u8(1); unit }"
LIMIT=("P13-BRANCH-WORK-LIMIT","P3-RESOURCE-LIMIT","LIMIT")
def bits(t): return 64 if t in("usize","isize") else int(t[1:])
def least(t): return 0 if t[0]=="u" else -(1<<bits(t)-1)
def most(t): return (1<<bits(t))-1 if t[0]=="u" else (1<<bits(t)-1)-1
class Checker:
    def __init__(s,cc,wd): s.cc=cc; s.wd=wd; s.memo={}; s.runs=0; os.makedirs(wd,exist_ok=True)
    def __call__(s,src):
        h=hashlib.sha1(src.encode()).hexdigest()
        if h not in s.memo:
            p=f"{s.wd}/{os.getpid()}-{threading.get_ident()}.nl"; open(p,"w").write(src); s.runs+=1
            try: r=subprocess.run([s.cc,"--errors=one","--check",p],capture_output=True,text=True,timeout=60)
            except subprocess.TimeoutExpired: s.memo[h]=(False,"TIMEOUT"); return s.memo[h]
            l=[x for x in (r.stdout+r.stderr).split("\n") if "error(" in x]
            s.memo[h]=(r.returncode==0,l[0].replace(p+":","")[:220] if l else "" if r.returncode==0 else f"exit {r.returncode}")
        return s.memo[h]
class Uses(Prog):
    def __init__(s,src,check):
        super().__init__(src); s.check=check; s.f={f["name"]:f for f in s.fn}; s.S=set()
        s.base="".join(s.src[a:b] for a,b in zip([0]+[f["e"]+1 for f in s.fn],[f["a"] for f in s.fn]+[len(s.src)]))
        s.text0={n:s.src[f["a"]:f["e"]+1].strip() for n,f in s.f.items()}
        s.calls={n:s.callees(t) for n,t in s.text0.items()}
        s.foreign=set(re.findall(r'^extern\(c[^)]*\)\s*type\s+(\w+)\s*;',s.b,re.M))
        s.used={}; s.derived={}; s.truth={}; s.edge={}
    def callees(s,text):
        from havoc import blank
        b=blank(text); b=b[b.index("{"):]
        return [n for n in s.f if re.search(r'(?<![\w@])'+n+r'\s*\(',b)]
    def shaped(s,n,text,shape,name):
        """The function for callers that give some ref parameters the same place: one parameter stands for them."""
        i=text.index("{"); b=text[i:]
        for p,q in shape: b=re.sub(r'(?<![\w@])'+p+r'(?!\w)',q,b)
        ps=", ".join(f"{p}: {t}" for p,t in s.params(n,shape))
        return f"fn {name}({ps}) -> {s.f[n]['ret']} {b}"
    def params(s,n,shape):
        """A parameter that stands for a ref<write> and a ref<read> has to be the ref<write>."""
        gone=dict(shape); w={gone.get(p,p) for p,t in s.f[n]["params"] if re.match(r'ref<\s*write',t)}
        return [(p,re.sub(r'^ref<\s*read','ref<write',t) if p in w else t) for p,t in s.f[n]["params"] if p not in gone]
    def shapes(s,text):
        """The nodes that the body calls. Only a name that is given twice counts as the same place."""
        out={}; b=text[text.index("{"):]
        for g in s.callees(text):
            for m in re.finditer(r'(?<![\w@])'+g+r'\s*\(',b):
                d=1; j=m.end()
                while d: d+={"(":1,")":-1}.get(b[j],0); j+=1
                first={}; sh=[]
                for (p,t),x in zip(s.f[g]["params"],split(b[m.end():j-1])):
                    if not t.startswith("ref<") or not re.fullmatch(r'\w+',x): continue
                    if x in first: sh.append((p,first[x]))
                    else: first[x]=p
                out.setdefault(g,set()).add(tuple(sh))
        return out
    def origins(s,b,x,params,pos,seen=()):
        """The places that x may stand for, each a path from a parameter or a local; None if it cannot be followed."""
        x=x.strip(); m=re.fullmatch(r'(\w+)((?:@\w+)*)',x)
        if m:
            v,fs=m[1],tuple(m[2].split("@")[1:])
            if v in seen: return None
            got=[(v,)] if v in params else []
            for q in re.finditer(r'\blet\s+'+v+r'\s*=(?!=)([^;]*);',b): got.append(q[1])
            for q in re.finditer(r'\bloan_\w+\(\s*(\w+)\s*\)\s*\{\s*\|\s*'+v+r'\s*\|',b):
                if q.start()<pos<=close(b,b.index("{",q.start())): got.append(("local "+q[1],))   # a loan is of a value that the function holds
            if not got: return [("local "+v,)+fs] if re.search(r'\blet\s+\w+\s*\{[^}]*\b'+v+r'\b[^}]*\}\s*=|\blet\s+'+v+r'\s*=\s*match\b',b) else None
            out=[]
            for g in got:
                o=[g] if isinstance(g,tuple) else [("local "+v,)] if re.match(r'\s*(try_heap_array|match|\{|if|\w+\s*\{|\w+<)',g) and not re.search(r'\b(element|subspan|array_span|ref_from_ptr)\(|@',g) else s.origins(b,g,params,pos,seen+(v,))
                if o is None: return None
                out+=[y+fs for y in o]
            return out
        m=re.match(r'(element|subspan|array_span)\(',x)
        if m and x.endswith(")"):
            o=s.origins(b,split(x[m.end():-1])[0],params,pos,seen)
            return None if o is None else [y+("*",) for y in o] if m[1]=="element" else o
        return None
    def overlapping(s,node):
        """The callees that the node calls with places that may overlap without being one name given twice."""
        t=s.node_text(node); b=t[t.index("{"):]; own={p for p,_ in s.params(*node)}; out=set()
        for g in s.callees(t):
            ps=s.f[g]["params"]; at=[i for i,(_,y) in enumerate(ps) if re.match(r'(Option<\s*)?(ref|span)<',y)]
            if len(at)<2 or not any("<write" in ps[i][1].replace(" ","") for i in at): continue
            for m in re.finditer(r'(?<![\w@])'+g+r'\s*\(',b):
                d=1; j=m.end()
                while d: d+={"(":1,")":-1}.get(b[j],0); j+=1
                xs=split(b[m.end():j-1])
                for k,i in enumerate(at):
                    for h in at[k+1:]:
                        if "<write" not in ps[i][1].replace(" ","")+ps[h][1].replace(" ",""): continue
                        if xs[i]==xs[h] and re.fullmatch(r'\w+',xs[i]) and ps[i][1].startswith("ref<") and ps[h][1].startswith("ref<"): continue   # a shape
                        x,y=s.origins(b,xs[i],own,m.start()),s.origins(b,xs[h],own,m.start())
                        if x is None or y is None or any(p[:len(q)]==q or q[:len(p)]==p for p in x for q in y): out.add(g)
        return out
    def node_text(s,node,over={}):
        n,sh=node; t=over.get(n,s.text0[n]); return s.shaped(n,t,sh,n+"__same") if sh else t
    def nodes(s,over={}):
        out=[]; todo=[(n,()) for n in s.f]
        while todo:
            x=todo.pop()
            if x in out: continue
            out.append(x); todo+=[(g,sh) for g,shs in s.shapes(s.node_text(x,over)).items() for sh in shs]
        return out
    def closure(s,n,over={}):
        out,todo=[],[n]
        while todo:
            x=todo.pop()
            if x in out: continue
            out.append(x); todo+=s.callees(over[x]) if x in over else s.calls[x]
        return out
    def owner(s,t): return t.strip() not in getattr(s,"foreign",()) and super().owner(t)
    # ---- the weakest implementation that keeps the facts S
    def leaf(s,t,path):
        x=f"hv_{t}()"; F=[a for a in s.S if a[0] in("lo","ge","hi","le") and a[1]==path]
        if not F: return x
        out="{ "; v=s.v(); out+=f"let {v} = {x}; "
        for a in sorted(F,key=lambda a:("lo","ge","hi","le").index(a[0])):
            w=s.v(); k=f"{t}({a[2]})" if a[0] in("lo","hi") else a[2]
            out+=f"let {w} = if ({v} {'>=' if a[0] in('lo','ge') else '<='} {k}) {{ {v} }} else {{ {k} }}; "; v=w
        return out+v+" }"
    def valp(s,t,path):
        t=t.strip()
        if t in INT: return s.leaf(t,path)
        g=re.fullmatch(r'(\w+)<(.*)>',t)
        if not any(a[0] in("lo","ge","hi","le") and a[1].startswith(path) for a in s.S) or s.owner(t): return s.val(t)
        if t.startswith("Option<"): return f"if (hv_bool()) {{ {t}::Some({s.valp(g[2],path+'/Some.0')}) }} else {{ {t}::None }}"
        if t.startswith("Result<"):
            a,b=split(g[2]); return f"if (hv_bool()) {{ {t}::Ok({s.valp(a,path+'/Ok.0')}) }} else {{ {t}::Err({s.valp(b,path+'/Err.0')}) }}"
        if t in s.st: return f"{t} {{ {', '.join(f+': '+s.valp(x,path+'@'+f) for f,x in s.st[t])} }}"
        if t in s.su:
            r=None
            for n,k,x in s.su[t]:
                if k=="(": c=f"{t}::{n}({', '.join(s.valp(y,f'{path}/{n}.{i}') for i,y in enumerate(x))})"
                elif k: c=f"{t}::{n} {{ {', '.join(y.split(':')[0]+': '+s.val(y.split(':')[1]) for y in x)} }}"
                else: c=f"{t}::{n}"
                r=c if r is None else f"if (hv_bool()) {{ {c} }} else {{ {r} }}"
            return r
        return s.val(t)
    def wr(s,place,t,ex):
        if ("same",place) in s.S: return ""
        if t in s.foreign: return f"hv_touch_{t}({place}); "      # C's own type: only C can write it
        if t.startswith("HeapArray<"): return super().wr(place,t,("keep",place) not in s.S)
        if t in s.st and (s.owner(t) or any(a[0]=="same" and a[1].startswith(place+"@") for a in s.S)):
            inner="".join(s.wr(f"{place}@{f}",x,ex) for f,x in s.st[t])
            if "@" not in place or not inner: return inner
            v=s.v(); return f"{{ let {v} = {place}; {re.sub(re.escape(place)+'@',v+'@',inner)}unit }}; "     # a part of a part needs a name
        return super().wr(place,t,ex)
    def weak(s,n,S):
        f=s.f[n]; s.S=set(S); s.n=0
        try:
            r=f["ret"]; f=dict(f,ret="unit"); b=s.body(f,"all"); f["ret"]=r
            assert b.endswith("unit"); b=b[:-4]+s.valp(r,"")
        finally: s.S=set()
        return s.src[f["a"]:f["o"]].strip()+" { "+b+" }"
    def able(s,n):
        f=s.f[n]
        if f["pre"].startswith("export") or n=="main": return False
        if n not in s.edge:
            try: s.weak(n,()); s.edge[n]=True
            except No: s.edge[n]=False
        return s.edge[n]
    def join(s,texts):
        t=s.base.rstrip()+"\n"+"\n".join(texts)+"\n"
        have=set(re.findall(r'fn (hv_\w+)\(',t)); need=sorted(set(re.findall(r'(hv_\w+)\(\)',t))-have)
        t+="".join(f"unchecked extern(c) fn hv_touch_{x}(x: ref<write,{x}>) -> unit;\n" for x in s.foreign if f"hv_touch_{x}(" in t)
        return t+"".join(f"unchecked extern(c) fn {h}() -> {h[3:]};\n" for h in need)
    # ---- facts
    def leaves(s,t,path=""):
        t=t.strip()
        if t in INT: return [(path,t)]
        if s.owner(t): return []
        g=re.fullmatch(r'(\w+)<(.*)>',t)
        if t.startswith("Option<"): return s.leaves(g[2],path+"/Some.0")
        if t.startswith("Result<"): a,b=split(g[2]); return s.leaves(a,path+"/Ok.0")+s.leaves(b,path+"/Err.0")
        if t in s.st: return [y for f,x in s.st[t] for y in s.leaves(x,path+"@"+f)]
        if t in s.su: return [y for n,k,x in s.su[t] if k=="(" for i,z in enumerate(x) for y in s.leaves(z,f"{path}/{n}.{i}")]
        return []
    def places(s,place,t):
        t=t.strip()
        if t.startswith("HeapArray<"): return [("keep",place),("same",place)]
        if t in s.st: return [y for f,x in s.st[t] for y in s.places(f"{place}@{f}",x)]
        return [("same",place)]
    def frame(s,n):
        out=[]
        for p,t in s.f[n]["params"]:
            g=re.fullmatch(r'ref<\s*write\s*,\s*(.*)>',t)
            if g: out+=s.places(p,g[1])
        return out
    def terms(s,n,t):
        return [p for p,x in s.f[n]["params"] if x==t]+[f"len({p})" for p,x in s.f[n]["params"] if t=="usize" and x.startswith("span<")]
    def typeof(s,place,n):
        p,*fs=place.split("@"); t=re.fullmatch(r'ref<\s*write\s*,\s*(.*)>',dict(s.f[n]["params"])[p])[1]
        for f in fs: t=dict(s.st[t])[f]
        return t
    def probe(s,n,a,sums=False,shape=()):
        """A caller of n that passes only if the fact is known after the call. The checker proves a
        difference and an arm that is never entered in two ways, so there are two forms."""
        f=s.f[n]; ps=", ".join(f"{p}: {t}" for p,t in s.params(n,shape)); call=f"{n}({', '.join(dict(shape).get(p,p) for p,_ in f['params'])})"
        if a[0] in("keep","same"):
            p,*fs=a[1].split("@"); a=(a[0],"@".join([dict(shape).get(p,p)]+fs))
        head=f"fn hv__probe({ps}) -> unit {{ "
        if a[0] in("keep","same"):
            done="" if not s.owner(f["ret"]) else None
            r=f"let hv_r = {call}; " if not s.owner(f["ret"]) else None
            if r is None: return None
            q,*fs=a[1].split("@")
            while len(fs)>1: head+=f"let hv_{fs[0]} = {q}@{fs[0]}; "; q=f"hv_{fs.pop(0)}"      # a part of a part needs a name
            t=s.typeof(a[1],n) if a[0]=="same" else None; a=(a[0],"@".join([q]+fs))
            if a[0]=="keep": return head+f"let hv_s = array_span({a[1]}); {r}let hv_l = len(hv_s); unit }}"
            if t in INT: return head+f"let hv_o = read({a[1]}); {r}if (read({a[1]}) == hv_o) {{ unit }} else {STOP} }}"
            if t=="bool" : return head+f"let hv_o = read({a[1]}); {r}if (hv_o) {{ if (read({a[1]})) {{ unit }} else {STOP} }} else {{ if (read({a[1]})) {STOP} else {{ unit }} }} }}"
            return None
        op={"hi":"<=","le":"<=","lo":">=","ge":">="}[a[0]]
        ty=dict(s.leaves(f["ret"]))[a[1]]; k=f"{ty}({a[2]})" if a[0] in("hi","lo") else a[2]
        def go(x,t,path):
            if not path and sums:
                if ty[0]=="u" or a[0] in("le","ge"): d=f"{k} - {x}" if op=="<=" else f"{x} - {k}"
                else:
                    far=most(ty)-a[2] if op=="<=" else a[2]-least(ty)
                    if far>most(ty): raise No("far")
                    d=f"{x} {'+' if op=='<=' else '-'} {ty}({far})"
                return f"{{ let hv_d = {d}; unit }}"
            if not path: return f"if ({x} {op} {k}) {{ unit }} else {STOP}"
            if path[0]=="@":
                m=re.match(r'@(\w+)',path); return go(f"{x}@{m[1]}",dict(s.st[t])[m[1]],path[m.end():])
            m=re.match(r'/(\w+)\.(\d+)',path); i=int(m[2]); g=re.fullmatch(r'(\w+)<(.*)>',t)
            if t.startswith("Option<"): arms=[("None",[]),("Some",[g[2]])]
            elif t.startswith("Result<"): arms=[("Ok",[split(g[2])[0]]),("Err",[split(g[2])[1]])]
            else: arms=[(v,(x2 if k2=="(" else [])) if k2!="{" else None for v,k2,x2 in s.su[t]]
            if None in arms: raise No("named payload")
            o=""
            for v,x2 in arms:
                ns=[s.v()+"_"+str(j) for j in range(len(x2))]
                o+=f"{v}{'('+', '.join(ns)+')' if ns else ''} => {{ {go(ns[i],x2[i],path[m.end():]) if v==m[1] else 'unit'} }}, "
            return f"match {x} {{ {o}}}"
        try: return head+f"let hv_r = {call}; "+go("hv_r",f["ret"],a[1])+" }"
        except No: return None
    def probes(s,n,a,shape=()): return [s.probe(n,a,False,shape)]+([s.probe(n,a,True,shape)] if a[0] in("hi","lo","le","ge") else [])
    def safe(s,n,shape,over):
        """The implementation itself, for this shape."""
        if not shape: return True
        c=s.closure(n,over); return s.check(s.join([over.get(x,s.text0[x]) for x in c]+[s.node_text((n,shape),over)]))[0]
    def holds(s,n,a,over={},shape=()):
        """Does the implementation of n (or its replacement in `over`) have the fact, for every argument?"""
        c=s.closure(n,over); k=(n,a,shape,tuple(sorted((x,over[x]) for x in c if x in over)))
        if k not in s.truth:
            t=over.get(n,s.text0[n]); own=t[t.index("{"):]
            # By the text no operation can reach the place, or the number in it is the same after the call.
            # The product knows this better: it notes each write.
            if a[0]=="same" and s.untouched(n,a[1],over): s.truth[k]=True
            else:
                s.truth[k]=any(p and s.check(s.join([over.get(x,s.text0[x]) for x in c]+[p]))[0] for p in s.probes(n,a,shape))
        return s.truth[k]
    def untouched(s,n,place,over,seen=()):
        """`place` is behind a ref parameter. True if no store, replace, loan or call in the text can write it."""
        if n in seen: return True
        t=over.get(n,s.text0[n]); b=t[t.index("{"):]; p,*fs=place.split("@")
        for m in re.finditer(r'(?<![\w@])'+p+r'(?!\w)((?:@\w+)*)',b):
            got=[x for x in m[1].split("@") if x]
            if not(got[:len(fs)]==fs or fs[:len(got)]==got): continue
            pre=b[:m.start()]; post=b[m.end():].lstrip()
            if re.search(r'\b(read|len)\(\s*$',pre) and post[:1]==")": continue
            if re.search(r'array_span\(\s*$',pre):
                if re.search(r'\b(store|copy_elements)\b|span<write',b) or s.callees(t): return False
                continue
            c=re.search(r'(?<![\w@])(\w+)\(([^(){};]*)$',pre)
            if c and c[1] in s.f and not got:
                i=c[2].count(","); q,ty=s.f[c[1]]["params"][i]
                if ty.startswith("ref<read"): continue
                if ty.startswith("ref<write") and s.untouched(c[1],"@".join([q]+fs),over,seen+(n,)): continue
            return False
        return True
    def const(s,n,path,t,kind):
        lo,hi=least(t),most(t)
        if kind=="hi":
            if s.holds(n,("hi",path,hi-1)):
                a,b=lo,hi-1
                while a<b:
                    m=(a+b)//2
                    if s.holds(n,("hi",path,m)): b=m
                    else: a=m+1
                return ("hi",path,a)
        elif s.holds(n,("lo",path,lo+1)):
            a,b=lo+1,hi
            while a<b:
                m=(a+b+1)//2
                if s.holds(n,("lo",path,m)): a=m
                else: b=m-1
            return ("lo",path,a)
    def facts(s,n):
        k=("facts",n)
        if k not in s.truth:
            o=[a for a in s.frame(n) if s.holds(n,a)]
            for path,t in s.leaves(s.f[n]["ret"]):
                o+=[a for a in (s.const(n,path,t,"hi"),s.const(n,path,t,"lo")) if a]
                o+=[a for x in s.terms(n,t) for a in(("le",path,x),("ge",path,x)) if s.holds(n,a)]
            s.truth[k]=frozenset(o)
        return s.truth[k]
    # ---- the record
    def alone(s,node,U,goal=None):
        """The node with its callees reduced to the facts U; `goal` is a fact of it that has to be known as well."""
        n,shape=node; ts={n:s.text0[n]}
        for c in s.calls[n]:
            if c!=n and U.get(c)==BODY:
                for x in s.closure(c): ts.setdefault(x,s.text0[x])
        for c in s.calls[n]:
            if c not in ts: ts[c]=s.weak(c,U.get(c,()))
        ts[n]=s.text0[n]; own=list(ts.values())
        if shape:
            own.append(s.node_text(node))
            if not goal and n not in s.calls[n]: own.remove(ts[n])
        r=(False,"no probe")
        for p in s.probes(n,goal,shape) if goal else [""]:
            if p is not None and not r[0]: r=s.check(s.join(own+[p]))
        return r
    def least_use(s,node,goal=None):
        n=node[0]; cs=[c for c in s.calls[n] if c!=n]; far=s.overlapping(node); U={c:BODY for c in cs if c in far or not s.able(c)}
        if s.alone(node,U,goal)[0]: return U
        full={c:U.get(c) or s.facts(c) for c in cs}
        if not s.alone(node,full,goal)[0]:
            full={c:BODY for c in cs}
            if not s.alone(node,full,goal)[0]: return None    # refused even with every body
        for c in cs:           # a whole callee first, then fact by fact
            for less in((),s.facts(c)) if full[c]==BODY and s.able(c) and c not in far else ((),) if s.able(c) and c not in far else ():
                t=dict(full,**{c:frozenset(less)})
                if s.alone(node,t,goal)[0]: full=t; break
        for c in cs:
            if full[c]!=BODY:
                for a in sorted(full[c],key=lambda a:(ORDER.index(a[0]),str(a))):   # keep the weaker fact
                    t=dict(full,**{c:full[c]-{a}})
                    if s.alone(node,t,goal)[0]: full=t
        return {c:x for c,x in full.items() if x}
    def record(s,node):
        if node not in s.used: s.used[node]=s.least_use(node)
        return s.used[node]
    def origin(s,node,a):
        """What the fact a of the node follows from."""
        k=(node,a); every={c:BODY for c in s.calls[node[0]] if c!=node[0]}
        if k not in s.derived:
            s.derived[k]=every     # stands for a cycle while it is open
            r=None if a[0]=="same" and not s.probe(node[0],a) else s.least_use(node,a)
            s.derived[k]=every if r is None else r
        return s.derived[k]
    # ---- the answer
    def still(s,g,a,over,seen=()):
        if g[0] in over: return s.holds(g[0],a,over,g[1])
        if not set(over)&set(s.closure(g[0])) or (g,a) in seen: return True
        return s.kept(g,s.origin(g,a),over,seen+((g,a),))
    def kept(s,node,U,over,seen=()):
        for g,shs in s.shapes(s.node_text(node)).items():
            if g==node[0]: continue
            if g in over and not all(s.safe(g,sh,over) for sh in shs): return False    # the call has to show more
            x=U.get(g,())
            if x==BODY:
                if set(over)&set(s.closure(g)): return False
            elif not all(s.still((g,sh),a,over,seen) for a in x for sh in shs): return False
        return True
    def survives(s,node,over):
        """True: the proof of the node does not have to be done again after the functions in `over` were replaced."""
        U=s.record(node); return U is not None and s.kept(node,U,over)
