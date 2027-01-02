import sys,os,subprocess; sys.path.insert(0,'/tmp/p'); import way36 as W
if sys.argv[1]=='s': import waysum36
from concurrent.futures import ThreadPoolExecutor
if sys.argv[1]=='s': import waysum36 as M
else: M=W
n=int(sys.argv[2]); prog=getattr(M,'prog'); bad=getattr(M,'bad',W.bad); L=[prog(x) for x in M.L[::n] if bad(x)]
def one(a):
    k,t=a; return subprocess.run(['/tmp/b9/forget','--check','/dev/stdin'],input=t,text=True,capture_output=True,env={**os.environ,'FORGET':str(k)}).returncode
for k in map(int,sys.argv[3:]):
    with ThreadPoolExecutor(4) as p: r=list(p.map(one,[(k,t) for t in L],chunksize=8))
    print(sys.argv[1],k,len(L),'accepted',r.count(0),'crash',sum(x not in(0,1,2,3,4) for x in r)); [print(t) for t in [t for t,x in zip(L,r) if x==0][:1]]
