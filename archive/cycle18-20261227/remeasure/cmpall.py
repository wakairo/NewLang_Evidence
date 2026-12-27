import sys,glob,subprocess,time
from concurrent.futures import ThreadPoolExecutor
A,B=sys.argv[1:3]
fs=sorted(glob.glob('/tmp/wmix/tests/**/*.nl',recursive=True))
def one(f):
    r=[]
    for c in (A,B):
        t=time.time()
        try:
            p=subprocess.run([c,f],capture_output=True,timeout=100); r.append((p.returncode,p.stderr,p.stdout)); 
        except subprocess.TimeoutExpired: r.append('TO')
        r.append(time.time()-t)
    return f,r
with ThreadPoolExecutor(3) as e: R=list(e.map(one,fs))
print(len(R),'diff',[f for f,r in R if r[0]!=r[2]][:10],'time',sum(r[1] for f,r in R),sum(r[3] for f,r in R))
for f,r in sorted(R,key=lambda x:-max(x[1][1],x[1][3]))[:12]: print(f[11:],round(r[1],2),round(r[3],2))
