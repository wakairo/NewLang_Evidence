# every allocation of --check fails once: out of memory (or the usual answer, when only the memory of the searches lost one)
import collections,json,os,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
nl,f=sys.argv[1:3]
def go(at,**e):
    p=subprocess.run([nl,'--check',f],env=dict(os.environ,LD_PRELOAD='/tmp/m/oom.so',AT=str(at),**e),capture_output=True,text=True); return p.returncode,p.stderr
ok=go(-1); n=int(go(-1,SHOW='1')[1].split()[-1]); at=range(1,n+1,max(1,n//3000))
with ThreadPoolExecutor(4) as x: R=list(x.map(go,at))
print(f,n,'allocations; plain',ok[0],collections.Counter('the usual answer' if r==ok else (r[0],r[1].strip().split('\n')[0][-70:]) for r in R))
