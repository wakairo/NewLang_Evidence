import subprocess,glob,os,sys
from concurrent.futures import ThreadPoolExecutor
M=[int(x) for x in sys.argv[1].split(',')]
F=sorted(set(glob.glob('/tmp/p18/src/tests/**/*.nl',recursive=True))|set(glob.glob('/tmp/p18/pl/archive/cycle18-plain/**/*.nl',recursive=True)))
def one(f):
    a=subprocess.run(['/tmp/p18/nl_h','--check',f],capture_output=True); a=(a.returncode,a.stderr)
    out=[]
    for m in M:
        b=subprocess.run(['/tmp/p18/nl_m3','--check',f],capture_output=True,env={**os.environ,'XF':str(m),'XC':'0'}); b=(b.returncode,b.stderr)
        if a!=b: out.append((m,a[0],b[0],b[1][:100]))
    return f,out
S,K=int(sys.argv[2]),4
F=F[S::K]
for f in F:
    f,o=one(f)
    for x in o: print(os.path.relpath(f,'/tmp/p18/src/tests'),x,flush=True)
