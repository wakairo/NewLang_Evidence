import subprocess,os,re,sys,json,collections
from concurrent.futures import ThreadPoolExecutor
nl="/tmp/bmix/newlangc"; T="/tmp/wmix/tests/"
j=json.load(open(T+"p2567/values.json"))
fs=[k for k,v in j.items() if "source" not in v and "refused" not in v and k.split("/")[0] in("p1579","p1587","p1596","p1598","p1615","p1623","p1335")]
def r(f,n):
    e=dict(os.environ,LD_PRELOAD="/tmp/c17/oom/f.so"); 
    if n is None: e.update(COUNT="1",FAILN="0")
    else: e["FAILN"]=str(n)
    p=subprocess.run([nl,"--check",T+f],env=e,capture_output=True,text=True,errors="replace"); return p.returncode,p.stderr
tot=collections.Counter(); bad=[]
for f in fs:
    rc,er=r(f,None); N=int(re.search(r"N=(\d+)",er)[1]); step=max(1,N//400)
    with ThreadPoolExecutor(4) as p:
        for n,(rc2,e2) in zip(range(1,N+1,step),p.map(lambda n:r(f,n),range(1,N+1,step))):
            tot[rc2]+=1
            if rc2<0 or rc2==0: bad.append((f,n,rc2,e2[:100]))
print(len(fs),tot,len(bad),bad[:8])
