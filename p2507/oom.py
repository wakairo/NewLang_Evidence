import subprocess,os,sys,random
from concurrent.futures import ThreadPoolExecutor
c,f=sys.argv[1:3]
E=dict(os.environ,LD_PRELOAD=''+os.environ['OOM_SO']+'')
q=subprocess.run([c,f],capture_output=True,env=dict(E,OOM_COUNT='1')); n=int(q.stderr.split()[-1]); print('allocations',n,q.returncode)
good=q.stdout
pts=range(1,n+1) if n<int(sys.argv[3]) else sorted(random.Random(1).sample(range(1,n+1),int(sys.argv[3])))
import collections
def r(k):
    x=subprocess.run([c,f],capture_output=True,env=dict(E,OOM_AT=str(k)))
    e=x.stderr.decode(); return k,x.returncode,('OUT-OF-MEMORY' in e or 'OUT_OF_MEMORY' in e or 'memory' in e),x.stdout==good,e[:150]
C=collections.Counter();ex={}
with ThreadPoolExecutor(2) as p:
    for k,rc,m,same,e in p.map(r,pts):
        key=(rc,m,same); C[key]+=1; ex.setdefault(key,(k,e))
for k in C: print(k,C[k],ex[k])
