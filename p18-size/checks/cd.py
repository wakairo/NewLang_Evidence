import subprocess,glob,sys
from concurrent.futures import ThreadPoolExecutor
from norm import norm
F=sorted(set(glob.glob('/tmp/p18/fin/**/*.nl',recursive=True)))
def one(f):
    a,b=[subprocess.run([x,f],capture_output=True,text=True) for x in('./nl_5c','./fb/newlangc')]
    return f if a.returncode==0 and norm(a.stdout)!=norm(b.stdout) else None
with ThreadPoolExecutor(2) as p: R=[x for x in p.map(one,F) if x]
open('cdiff.txt','w').write('\n'.join(R)); print(len(R)); print('\n'.join(x for x in R))
