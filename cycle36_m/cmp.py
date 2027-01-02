"""cmp.py NORMAL HIDDEN DIR...: exit codes of two versions; new acceptances, and how many right programs are refused."""
import sys,subprocess,pathlib,collections,time
from concurrent.futures import ThreadPoolExecutor
N,H=sys.argv[1:3]; I=[str(f) for d in sys.argv[3:] for f in sorted(pathlib.Path(d).rglob('*.nl'))]
def one(f):
    r=[]
    for v in(N,H):
        try: r.append(subprocess.run([v,'--check',f],capture_output=True,timeout=60).returncode)
        except subprocess.TimeoutExpired: r.append('T')
    return f,r
t=time.time(); R=list(ThreadPoolExecutor(4).map(one,I)); print(len(R),collections.Counter(tuple(r) for _,r in R),round(time.time()-t))
for f,r in R:
    if r[0]!=0 and r[1]==0: print('ONLY HIDDEN',f)
    if r[1] not in(0,1,2,3) : print('ODD',r,f)
open('/tmp/cmp-lost.txt','w').write('\n'.join(f for f,r in R if r[0]==0 and r[1]!=0))
