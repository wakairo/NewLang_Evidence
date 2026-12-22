import re,subprocess
from concurrent.futures import ThreadPoolExecutor
exec(open('lpz.py').read().split("if __name__")[0])
N='/tmp/nb/newlangc'
def ck1(t,n):
    p=f'/tmp/ev/v/_pi{n}.nl'; open(p,'w').write(t); q=subprocess.run([N,'--check',p],capture_output=True,text=True); return 'P3-INTERNAL' in q.stderr
def j(s):
    for i in range(4000):
        z=prog(G(s*10000+i),'rare' if s%2 else 'legal')
        if z: break
    else: return
    t=z[0]
    if not ck1(t,s): return
    ch=True
    while ch:
        ch=False; L=t.split('\n')
        for i in range(len(L)):
            for w in(6,5,4,3,2,1):
                u='\n'.join(L[:i]+L[i+w:])
                if len(u)<len(t) and ck1(u,s): t=u; ch=True; break
            if ch: break
    return s,t
with ThreadPoolExecutor(4) as ex:
    for r in ex.map(j,range(800,5000,2)):
        if r: print('#',r[0]); print(r[1])
