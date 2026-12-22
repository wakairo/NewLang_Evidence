import runpy,sys,subprocess
from concurrent.futures import ThreadPoolExecutor
m=runpy.run_path('/home/user/NewLang_Compiler/tests/p2430/run.py'); B=sys.argv[1]
jobs=[]
for T in m['BITS']:
    for u in m['consumers'](T):
        for n,k in enumerate(m['CARRIERS']):
            for g in (0,1): jobs.append((T,u,(k,),g))
types=list(m['BITS']); N=list(m['CARRIERS'])
for n,a in enumerate(N):
    T=types[n%len(types)]; us=list(m['consumers'](T)); u=us[n//len(types)%len(us)]
    for i,b in enumerate(N):
        if m["supported"]((m["CARRIERS"][a],m["CARRIERS"][b])): jobs.append((T,u,(a,b),i%2))
def one(j):
    T,u,ch,g=j; out=[]
    for w in (0,1):
        t=m['function']('run',T,u,tuple(m['CARRIERS'][c] for c in ch),wide=bool(w),guarded=bool(g))[0]
        t+=m['UNIT_MAIN'] if w else f'fn main() -> unit {{ let a = run({T}({m["consumers"](T)[u][0]}), true); let b = run({T}({m["limits"](T)[1]}), false); unit }}\n'
        f=f'/tmp/w/pg/z_{T}_{u}_{"_".join(ch)}_{g}_{w}.nl'; open(f,'w').write(t); r=subprocess.run([B,f],capture_output=True,text=True)
        if (r.returncode==0)==bool(w) or 'INTERNAL' in r.stderr or (w and 'error(precision)' not in r.stderr): out.append((j,w,r.stderr.split('error',1)[-1][:90]))
    return out
from collections import Counter
C=Counter(); s=[]
with ThreadPoolExecutor(4) as p:
    for o in p.map(one,jobs):
        for x in o: C[x[2]]+=1; s.append(x)
print(len(jobs),len(s),C)
for x in [y for y in s if "UNKNOWN" not in y[2]]: print(x)
