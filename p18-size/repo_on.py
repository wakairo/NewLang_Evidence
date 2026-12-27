import subprocess,sys,glob,os,collections
from concurrent.futures import ThreadPoolExecutor
F=sorted(set(glob.glob('/tmp/p18/src/tests/**/*.nl',recursive=True)))
def one(f):
    a,b=[subprocess.run([x,'--check',f],capture_output=True) for x in ('/tmp/p18/nloff',sys.argv[1])]
    return f,(a.returncode,a.stderr)==(b.returncode,b.stderr),a.returncode,b.returncode,b.stderr[:200]
with ThreadPoolExecutor(3) as p: R=list(p.map(one,F))
print(len(R),[r for r in R if not r[1]][:8],sum(not r[1] for r in R))
