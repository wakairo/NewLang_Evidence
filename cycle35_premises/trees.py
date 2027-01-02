# verdict+diagnosis of random trees, base against new
import sys,os,subprocess,importlib.util
from concurrent.futures import ThreadPoolExecutor
sp=importlib.util.spec_from_file_location('e','/home/user/w/wt_s3/tests/p2657/edges.py'); e=importlib.util.module_from_spec(sp); sp.loader.exec_module(e)
new,old,a,b=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4])
os.makedirs('/tmp/ed/g',exist_ok=True)
def one(k):
    seed,kind,drop=k
    t=e.Tree(seed,kind,True) if drop else e.Tree(seed,kind)
    f=f'/tmp/ed/g/{kind}{int(drop)}_{seed}.nl'; open(f,'w').write((e.PTR if kind=='ptr' else e.HEAP)+t.source(seed))
    r=[subprocess.run([x,'--check',f],capture_output=True) for x in (new,old)]
    r=[(x.returncode,x.stdout+x.stderr) for x in r]
    if r[0]==r[1]: os.remove(f)
    return k,r[0][0],r[1][0],r[0]==r[1]
ks=[(s,k,d) for s in range(a,b) for k in ('ptr','heap') for d in ((False,True) if k=='ptr' else (False,))]
from collections import Counter
c=Counter()
with ThreadPoolExecutor(8) as p:
    for k,n,o,same in p.map(one,ks):
        c[(k[1],k[2],n,o,same)]+=1
        if not same and sum(v for q,v in c.items() if not q[4])<6: print(k,n,o)
for q,v in sorted(c.items()): print(q,v)
