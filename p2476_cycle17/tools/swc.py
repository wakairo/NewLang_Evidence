import subprocess,sys,collections,re
from concurrent.futures import ThreadPoolExecutor
A,B=sys.argv[1:3]
F=[f for f in subprocess.run(['git','ls-files','*.nl'],capture_output=True,text=True).stdout.split('\n') if f]
def r(c,f,a):
    p=subprocess.run([c]+a+[f],capture_output=True,timeout=300);return p.returncode,p.stdout,p.stderr.decode(errors='replace')
M=[[],['--check'],['--contracts=assume']]
def one(f):return f,[(r(A,f,a),r(B,f,a)) for a in M]
def code(e):
    m=re.search(r'\[([A-Z][A-Z0-9-]+)\]',e);return m[1] if m else ''
D=collections.defaultdict(list);n=0
with ThreadPoolExecutor(3) as ex:
    for f,x in ex.map(one,F):
        L=bool(re.search(r'\bLiveTail\b',open(f).read()))
        for (a,b),m in zip(x,M):
            n+=1
            if a!=b:
                k='verdict' if (a[0],code(a[2]))!=(b[0],code(b[2])) else 'C' if a[1]!=b[1] else 'message'
                D[(' '.join(m) or 'c',k,a[0],code(a[2]) if k!='C' else '',b[0],code(b[2]) if k!='C' else '','LiveTail' if L else 'OTHER')].append(f)
print(n)
for k,v in sorted(D.items(),key=lambda z:-len(z[1])):print(len(v),k,v[:2])
