import subprocess,re,collections as C
from concurrent.futures import ThreadPoolExecutor
fs=open('/tmp/resc2').read().split()
def g(f):
    r=subprocess.run(['/tmp/only7','--check',f],capture_output=True,text=True)
    m=re.search(r'\[([A-Z0-9-]+)\]: (.*)',r.stderr); return f,r.returncode,m and m.groups()
T=C.defaultdict(C.Counter); U=C.Counter()
for f,c,m in ThreadPoolExecutor(4).map(g,fs):
    if not c: continue
    k,t=m; r='repo' if 'wt_c20' in f or not f.startswith('/') else 'rand'
    U[k,t if 'SUMMARY' in k else '']+=1
    a=('持ち主・link・ptr' if re.search('takes|lends|returns another',t) else '同じ場所' if k=='SUMMARY-PREMISE' else '数の関係' if re.search('USIZE|SPAN-|INTEGER|NUMERIC',k) else '上限' if 'LIMIT' in k else 'route' if 'route' in t else 'effect' if 'no name' in t else k+t)
    T[a][r]+=1
for k,v in T.items(): print(k,dict(v))
print(U)
