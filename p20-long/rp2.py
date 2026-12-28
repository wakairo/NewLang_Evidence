import subprocess,sys,glob,re,collections,time
from concurrent.futures import ThreadPoolExecutor
A,B=sys.argv[1:3]
F=sorted(set(glob.glob('/tmp/p20/s/**/*.nl',recursive=True)))
def one(f):
    o=[]
    for m in ([],['--check']):
        for x in (A,B):
            t=time.time(); r=subprocess.run([x,*m,f],capture_output=True); o.append((r.returncode,r.stdout,r.stderr,time.time()-t))
    return f,o
with ThreadPoolExecutor(4) as p: R=list(p.map(one,F))
print(len(R), collections.Counter(o[0][0] for f,o in R))
for f,o in R:
    for i in (0,2):
        if o[i][:3]!=o[i+1][:3]: print('DIFF',f,i,o[i][0],o[i+1][0],o[i+1][2][:200])
print('time',*[sum(o[i][3] for f,o in R) for i in range(4)])
for f,o in sorted(R,key=lambda r:-r[1][0][3])[:6]: print(f[12:],[round(x[3],2) for x in o])
