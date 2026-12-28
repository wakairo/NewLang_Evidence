import subprocess,sys,time,glob,re,os
from concurrent.futures import ThreadPoolExecutor
def r(a):
    x,f=a;t=time.time()
    try: p=subprocess.run([x,'--check',f],capture_output=True,text=True,timeout=55); m='ok' if p.returncode==0 else p.stderr[:160]
    except subprocess.TimeoutExpired: m='>55s'
    return time.time()-t,m
F=sys.argv[1:]
X=['/tmp/keep19/nl_m','/tmp/p20/rel/newlangc']
with ThreadPoolExecutor(2) as p: R=list(p.map(r,[(x,f) for f in F for x in X]))
for i,f in enumerate(F): print(f'{f:18}',*['%.2f'%R[2*i+j][0] for j in(0,1)],'same' if R[2*i][1]==R[2*i+1][1] else 'DIFF',R[2*i+1][1])
