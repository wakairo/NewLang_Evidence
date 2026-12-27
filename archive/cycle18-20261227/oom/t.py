import subprocess,os,re,json,collections,types,sys
from concurrent.futures import ThreadPoolExecutor
T="/tmp/wmix/tests/"; src=open(T+"p2567/reuse.py").read().split("def run(")[0].replace("newlangc, cc = sys.argv[1:]","")
g={}; exec(src,g); L=[]
def w(name,t): p=f"/tmp/c17/oom/w/{len(L)}.nl"; open(p,"w").write(t); L.append(p)
for k,(d,a,b) in g["PAIRS"].items():
    for uses in((b,),(a,b)):
        w(k,f"{d}\nfn t(n: usize, m: usize) -> unit {{\n{g['ARRAY']}\n"+"\n".join("{ "+u+" unit };" for u in uses)+"\nunit }\nfn main() -> unit { unit }\n")
for k,v in json.load(open(T+"p2567/values.json")).items():
    if "refused" in v: w(k,v["source"] if "source" in v else open(T+k).read())
def r(nl,f,n):
    e=dict(os.environ,LD_PRELOAD="/tmp/c17/oom/f.so",FAILN=str(n)); 
    if n==0:e["COUNT"]="1"
    p=subprocess.run([nl,"--check",f],env=e,capture_output=True,text=True,errors="replace"); return p.returncode,p.stderr
for nl in sys.argv[1:]:
    tot=collections.Counter(); bad=[]
    for f in L:
        rc,er=r(nl,f,0); assert rc==3,(f,rc,er[:200]); N=int(re.search(r"N=(\d+)",er)[1]); step=max(1,N//300)
        with ThreadPoolExecutor(4) as p:
            for n,(c,_) in zip(range(1,N+1,step),p.map(lambda n:r(nl,f,n),range(1,N+1,step))):
                tot[c]+=1
                if c<=0: bad.append((f,n,c))
    print(nl,len(L),tot,bad[:8])
