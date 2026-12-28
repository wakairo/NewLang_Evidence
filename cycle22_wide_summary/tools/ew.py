import sys,re,subprocess,time,collections,importlib.util
from concurrent.futures import ThreadPoolExecutor
sys.argv=['x',sys.argv[1]]
s=importlib.util.spec_from_file_location('e','/home/user/w/wt_c20/tests/p2596/effects.py');e=importlib.util.module_from_spec(s);s.loader.exec_module(e)
H="fn next9(n: usize, from: usize) -> usize { loop (i = from) { if (i < n && i % usize(3) != usize(0)) { continue(i + usize(1)); } else { break i; } } }\n"
B="let k9 = loop (at = usize(0), k = usize(0)) { let t = next9(n, at); if (t < n) { continue(t + usize(1), k + usize(1)); } else { break k; } }; "
def wide(t): return H+re.sub(r'(?m)^(fn h\(.*?\) -> \S+ \{ )',lambda m:m[1]+B,t)
C=list(e.cases())
def run(j):
    i,t=j; p=f'/tmp/ew/{i}.nl'; open(p,'w').write(t); t0=time.time()
    a=subprocess.run([sys.argv[1],'--check',p],capture_output=True,text=True)
    au=subprocess.run([sys.argv[1],'--audit-summaries',p],capture_output=True,text=True)
    import json
    tot=json.loads(au.stdout.splitlines()[-1]) if au.stdout else {}
    return a.returncode,a.stderr[:300],time.time()-t0,tot.get('told_wide'),tot.get('wrong'),tot.get('denied')
import os;os.makedirs('/tmp/ew',exist_ok=True)
t0=time.time()
with ThreadPoolExecutor(3) as x: R=list(x.map(run,enumerate(wide(t) for c in C for t in c[2:])))
print('time',time.time()-t0)
c=collections.Counter()
for (k,n,_,_),w,r in zip(C,R[::2],R[1::2]):
    c[k,w[0],r[0],'W' if r[3] else '-']+=1
    if w[0]!=3: print('BAD',k,n)
    for q in (w,r):
        if q[4] or q[5]: print('AUD',k,n,q)
print(*c.items(),sep='\n')
