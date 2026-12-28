#!/usr/bin/env python3
"""Replace one function at a time by an implementation that keeps only its signature.
usage: havoc.py <newlangc> <workdir> <out.json> program.nl ...

Modes for each function (the callers are never changed):
  all     every value the signature lets it write or return is an unknown value; heap arrays behind ref<write> are exchanged
  keep    as `all`, but heap arrays behind ref<write> stay in place
  result  calls the original, then returns an unknown result
  writes  calls the original, then overwrites everything, and returns the original result
An unknown value comes from an `unchecked extern(c)` function. Only --check is used; nothing runs."""
import sys,re,os,json,subprocess,time
from concurrent.futures import ThreadPoolExecutor
INT={"u8","u16","u32","u64","i8","i16","i32","i64","usize","isize"}
class No(Exception): pass
def split(s):
    out,d,c=[],0,""
    for ch in s:
        if ch in "<({[": d+=1
        if ch in ">)}]": d-=1
        if ch=="," and d==0: out.append(c.strip()); c=""
        else: c+=ch
    if c.strip(): out.append(c.strip())
    return out
def blank(src):  # comments and strings to spaces, same length
    return re.sub(r'//[^\n]*|"(\\.|[^"\\\n])*"',lambda m:" "*len(m[0]),src)
def close(s,i):
    d=0
    for j in range(i,len(s)):
        if s[j]=="{": d+=1
        if s[j]=="}":
            d-=1
            if d==0: return j
    raise No("brace")
class Prog:
    def __init__(p,src):
        for a in re.findall(r'^type\s+(\w+)\s*=\s*([^;]+);',src,re.M): src=re.sub(r'(?<!type )\b'+a[0]+r'\b',a[1].strip(),src)
        p.src=src; b=p.b=blank(src); p.st={}; p.su={}; p.fn=[]; p.n=0
        for m in re.finditer(r'^\s*(struct|sum)\s+(\w+)\s*\{',b,re.M):
            body=b[m.end():close(b,m.end()-1)]
            if m[1]=="struct": p.st[m[2]]=[tuple(x.strip() for x in f.split(":",1)) for f in split(body)]
            else:
                v=[]
                for a in split(body):
                    n=re.match(r'\w+',a)[0]; r=a[len(n):].strip()
                    v.append((n,r[:1],split(r[1:-1]) if r else []))
                p.su[m[2]]=v
        for m in re.finditer(r'^((?:export\(c\)|private|)\s*)fn\s+(\w+)\s*\(([^{]*)\)\s*->\s*([^{]+?)\s*\{',b,re.M):
            e=close(b,m.end()-1)
            p.fn.append(dict(pre=m[1].strip(),name=m[2],params=[tuple(x.strip() for x in q.replace("nonnull ","").split(":",1)) for q in split(m[3])],ret=m[4].strip(),a=m.start(),o=m.end()-1,e=e))
    def v(p): p.n+=1; return f"hv{p.n}"
    def owner(p,t):
        t=t.strip()
        if t.startswith("HeapArray<"): return True
        if t in INT or t in("bool","unit","byte","m8","m16","m32","m64"): return False
        g=re.fullmatch(r'(\w+)<(.*)>',t)
        if g and g[1] in("Option","Array"): return p.owner(split(g[2])[0])
        if g and g[1]=="Result": return any(map(p.owner,split(g[2])))
        if t in p.st: return any(p.owner(x) for _,x in p.st[t])
        if t in p.su: return any(p.owner(y.split(":")[-1]) for _,_,x in p.su[t] for y in x)
        raise No("type "+t)
    def val(p,t):
        t=t.strip()
        if t in INT or t in("bool","byte"): return f"hv_{t}()"
        if t in("m8","m16","m32","m64"): return f"{t}(hv_usize())"
        if t=="unit": return "unit"
        g=re.fullmatch(r'(\w+)<(.*)>',t)
        if t.startswith("Option<"):
            u=g[2]
            if u.startswith("HeapArray<"): return f"try_heap_array<{u[10:-1]}>(hv_usize())"
            if p.owner(u): return p.own(u,lambda x:f"{t}::Some({x})",f"{t}::None")
            return f"if (hv_bool()) {{ {t}::Some({p.val(u)}) }} else {{ {t}::None }}"
        if t.startswith("Result<") and not p.owner(t):
            a,b=split(g[2]); return f"if (hv_bool()) {{ {t}::Ok({p.val(a)}) }} else {{ {t}::Err({p.val(b)}) }}"
        if t.startswith("Array<"):
            u,n=split(g[2]); n=int(n)
            if n>256: raise No("array "+t)
            return f"{t}{{{', '.join(p.val(u) for _ in range(n))}}}"
        if p.owner(t): raise No("returns an owner "+t)
        if t in p.st: return f"{t} {{ {', '.join(f+': '+p.val(x) for f,x in p.st[t])} }}"
        if t in p.su:
            r=None
            for n,k,x in p.su[t]:
                c=f"{t}::{n}" if not k else f"{t}::{n}({', '.join(map(p.val,x))})" if k=="(" else f"{t}::{n} {{ {', '.join(y.split(':')[0]+': '+p.val(y.split(':')[1]) for y in x)} }}"
                r=c if r is None else f"if (hv_bool()) {{ {c} }} else {{ {r} }}"
            return r
        raise No("type "+t)
    def own(p,t,wrap,none):   # a struct with heap arrays: allocate them one after another
        if t not in p.st: raise No("owner "+t)
        hs=[(f,x) for f,x in p.st[t] if p.owner(x)]
        if any(not x.startswith("HeapArray<") for _,x in hs): raise No("nested owner "+t)
        def go(i,got):
            if i==len(hs): return wrap(f"{t} {{ {', '.join(f+': '+(got[f] if f in got else p.val(x)) for f,x in p.st[t])} }}")
            n=p.v(); rel=" ".join(f"release_heap({g});" for g in got.values())
            return f"match try_heap_array<{hs[i][1][10:-1]}>(hv_usize()) {{ None => {{ {rel} {none} }}, Some({n}) => {{ {go(i+1,{**got,hs[i][0]:n})} }}, }}"
        return go(0,{})
    def wr(p,place,t,ex):     # overwrite a place reached through ref<write>
        if t.startswith("HeapArray<"):
            n=p.v(); i=p.v(); u=t[10:-1]
            s=""
            if ex: s=f"match try_heap_array<{u}>(hv_usize()) {{ None => {{ unit }}, Some({n}) => {{ release_heap(replace({place}, {n})); unit }}, }}; "
            return s+p.fill(f"array_span({place})",u)
        g=re.fullmatch(r'Array<(.*)>',t)
        if g and not p.owner(t): return p.fill(f"array_span({place})",split(g[1])[0])
        if not p.owner(t): return f"store({place}, {p.val(t)}); "
        if t in p.st: return "".join(p.wr(f"{place}@{f}",x,ex) for f,x in p.st[t])
        raise No("write through an owner sum "+t)
    def fill(p,span,u):
        if p.owner(u): raise No("span of owners")
        i=p.v(); return f"loop ({i} = usize(0)) {{ if ({i} >= len({span})) {{ break unit; }} else {{ unit }}; store(element({span}, {i}), {p.val(u)}); continue({i} + usize(1)); }}; "
    def body(p,f,mode):
        s=""
        if mode in("result","writes"):
            for n,t in f["params"]:
                pass
            s+=f"let hv_r = {f['name']}__o({', '.join(n for n,_ in f['params'])}); "
        if mode!="result":
            for n,t in f["params"]:
                g=re.fullmatch(r'(ref|span)<\s*(\w+)\s*,\s*(.*)>',t)
                if g:
                    if g[2]=="write": s+=p.wr(n,g[3],mode=="all") if g[1]=="ref" else p.fill(n,g[3])
                    elif g[2]!="read": raise No("param "+t)
                elif t.startswith("HeapArray<"):
                    if mode!="writes": s+=f"release_heap({n}); "
                elif p.owner(t):
                    if mode=="writes": continue
                    if t not in p.st: raise No("takes an owner "+t)
                    ns=[(x,y,p.v()) for x,y in p.st[t]]
                    s+=f"let {t} {{ {', '.join(x+': '+z for x,_,z in ns)} }} = {n}; "
                    for x,y,z in ns:
                        if y.startswith("HeapArray<"): s+=f"release_heap({z}); "
                        elif p.owner(y): raise No("takes an owner "+t)
        if mode=="writes": return s+"hv_r"
        if mode=="result" and p.owner(f["ret"]): raise No("result owner")
        return s+p.val(f["ret"])
    def text(p,reps):
        out=p.src; 
        for f,mode in sorted(reps,key=lambda x:-x[0]["o"]):
            b=p.body(f,mode); orig=p.src[f["a"]:f["e"]+1]
            keep=""
            if mode in("result","writes"): keep="\n"+re.sub(r'\bfn\s+'+f["name"]+r'\b','fn '+f["name"]+'__o',orig.lstrip(),count=1)
            out=out[:f["o"]]+"{ "+b+" }"+keep+out[f["e"]+1:]
        used=sorted(set(re.findall(r'hv_(\w+)\(\)',out)))
        return out.rstrip("\n")+"\n"+"".join(f"unchecked extern(c) fn hv_{t}() -> {t};\n" for t in used)
def owner_of(text,line):
    n="?"
    for m in re.finditer(r'^\s*(?:export\(c\)\s*|private\s*)?fn\s+(\w+)',blank(text),re.M):
        if text.count("\n",0,m.start()+len(m[0])-1)+1<=line: n=m[1]
    return n
def main():
    cc,wd,outp=sys.argv[1:4]; os.makedirs(wd,exist_ok=True); jobs=[]; res={}
    def check(path,src):
        open(path,"w").write(src); t=time.time()
        try: r=subprocess.run([cc,"--errors=one","--check",path],capture_output=True,text=True,timeout=120)
        except subprocess.TimeoutExpired: return dict(rc=-9,msg="timeout",at="",s=120)
        l=(r.stdout+r.stderr).strip().split("\n"); m=re.match(re.escape(path)+r':(\d+):\d+',l[0])
        notes=[owner_of(src,int(x)) for x in re.findall(re.escape(path)+r':(\d+):\d+-[\d:]+: note: while checking',"\n".join(l))]
        return dict(rc=r.returncode,msg=l[0].replace(path+":",""),at=owner_of(src,int(m[1])) if m else "",via=notes,s=round(time.time()-t,2))
    for path in sys.argv[4:]:
        p=Prog(open(path).read()); key="/".join(path.split("/")[-2:])[:-3]; res[key]={"base":None,"fns":{}}
        jobs.append((key,None,None,p.src))
        for f in p.fn:
            called=len(re.findall(r'\b'+f["name"]+r'\s*\(',p.b))-1
            if f["pre"].startswith("export") or f["name"]=="main" or called<1: continue
            r=res[key]["fns"][f["name"]]={"calls":called,"sig":", ".join(t for _,t in f["params"])+" -> "+f["ret"]}
            for mode in("all","keep","result","writes"):
                try:
                    src=p.text([(f,mode)])
                    jobs.append((key,f["name"],mode,src))
                except No as e: r[mode]={"rc":"untried","msg":str(e)}
    def run(j):
        key,fn,mode,src=j; r=check(f"{wd}/{key.replace('/','_')}.{fn or 'base'}.{mode or ''}.nl",src)
        if fn: res[key]["fns"][fn][mode]=r
        else: res[key]["base"]=r
    with ThreadPoolExecutor(4) as ex: list(ex.map(run,jobs))
    json.dump(res,open(outp,"w"),indent=1,ensure_ascii=False)
    for k,r in res.items():
        print(k,"base",r["base"]["rc"],r["base"]["s"],"fns",len(r["fns"]),{m:{c:sum(1 for f in r["fns"].values() if f[m]["rc"]==c) for c in {f[m]["rc"] for f in r["fns"].values()}} for m in("all","keep","result","writes")})
if __name__=="__main__": main()
