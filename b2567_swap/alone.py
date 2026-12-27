#!/usr/bin/env python3
"""Keep the body of ONE function; give every other function an implementation that keeps only its signature.
If each function passes this way, no function needs a fact from the body of another one.
usage: alone.py <newlangc> <workdir> <out.json> <all|keep> program.nl ..."""
import sys,json,subprocess,time,os
from concurrent.futures import ThreadPoolExecutor
from havoc import Prog,No
cc,wd,outp,mode=sys.argv[1:5]; os.makedirs(wd,exist_ok=True); res={}
for path in sys.argv[5:]:
    p=Prog(open(path).read()); key="/".join(path.split("/")[-2:])[:-3]
    ok=[];un=[]
    for f in p.fn:
        if f["name"]=="main" or f["pre"].startswith("export"): continue
        try: p.body(f,mode); ok.append(f)
        except No as e: un.append((f["name"],str(e)))
    def one(f):
        out=f"{wd}/{key.replace('/','_')}.alone.{mode}.{f['name']}.nl"
        q=Prog(p.src); g=[x for x in ok if x["name"]!=f["name"]]
        open(out,"w").write(q.text([(x,mode) for x in g])); t=time.time()
        x=subprocess.run([cc,"--errors=one","--check",out],capture_output=True,text=True)
        return f["name"],dict(rc=x.returncode,s=round(time.time()-t,3),msg=(x.stdout+x.stderr).split("\n")[0].replace(out+":","")[:260])
    t=time.time()
    with ThreadPoolExecutor(4) as ex: r=dict(ex.map(one,p.fn))
    res[key]=dict(untried=un,fns=r); bad={n:v for n,v in r.items() if v["rc"]}
    print(key,mode,"functions",len(r),"pass alone",len(r)-len(bad),"kept with body because untried",[n for n,_ in un],"sum",round(sum(v["s"] for v in r.values()),2),"s max",max(v["s"] for v in r.values()))
    for n,v in bad.items(): print("   ",n,v["msg"][:170])
json.dump(res,open(outp,"w"),indent=1,ensure_ascii=False)
