import subprocess,sys,glob,re,collections
from concurrent.futures import ThreadPoolExecutor
A,B=sys.argv[1:3]
F=sorted(set(glob.glob('/tmp/p19/s/**/*.nl',recursive=True)))
def one(f):
    a,b=[subprocess.run([x,f],capture_output=True,text=True) for x in(A,B)]
    return f,a,b
code=lambda r:(re.findall(r'\[([A-Z0-9-]+)\]',r.stderr) or ['ok'])[0]
with ThreadPoolExecutor(4) as p: R=list(p.map(one,F))
c=collections.Counter((a.returncode,b.returncode) for f,a,b in R); print(len(R),c)
for f,a,b in R:
    if a.returncode!=b.returncode and b.returncode==0 : print('NEW',f[12:],code(a))
L=collections.Counter(code(b) for f,a,b in R if a.returncode==0 and b.returncode); print('lost',L.most_common(12)); print([f[12:] for f,a,b in R if a.returncode==0 and b.returncode][:12])
for f,a,b in R:
    if a.returncode==0 and b.returncode: print(f[12:],b.stderr.split(': ',1)[1][:140].replace('\n',' ') )
