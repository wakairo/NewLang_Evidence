import subprocess,glob,sys,collections,os,re
from concurrent.futures import ThreadPoolExecutor
def f(a):
    b,p=a
    r=subprocess.run([f'/tmp/w/{b}/b/newlangc',p],capture_output=True,text=True,errors='replace',timeout=60)
    m=re.search(r'\[([A-Z0-9-]+)\]',r.stderr); return (r.returncode==0, r.stdout if r.returncode==0 else (m[1] if m else r.stderr[:80]))
P=sorted(glob.glob('/tmp/probes/**/*.nl',recursive=True))
with ThreadPoolExecutor(4) as e: R=list(e.map(f,[(b,p) for p in P for b in('old','new')]))
o,n=R[::2],R[1::2]
print(len(P),sum(x[0] for x in o),sum(x[0] for x in n))
strip=lambda s:re.sub(r'(?m)^.*(newlangc|compiler|version).*$','',s,flags=re.I)
for p,a,b in zip(P,o,n):
    if a[0]!=b[0]: print('CHG',p,a[1][:60] if not a[0] else 'ok',b[1][:60] if not b[0] else 'ok')
print('C differs',sum(a[0] and b[0] and strip(a[1])!=strip(b[1]) for a,b in zip(o,n)))
