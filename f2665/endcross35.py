"""終える権利の仮引数（PR 2694）と、くり返しの持ち主の取り替え（PR 2692）を合わせる。今までの組の後始末を、関数 zfin に置き換えても、合否が同じか。
usage: endcross35.py newlangc [loop34の種 本数]"""
import sys,re,collections,subprocess,tempfile,os
from concurrent.futures import ThreadPoolExecutor
A=sys.argv[1:]; sys.argv=['x']; import outer35,delay35,carry35,loop34
K=A[0]; S,N=(int(A[1]),int(A[2])) if len(A)>2 else (970000000,1500)
PAT=re.compile(r'let (e\w*) = loan_exclusive_read\((\w+)\) \{ \|(\w+)\| destroy\((\w+), \3\) \}; deallocate\((\w+), erase_slot<(\w+)>\(\1\)\);')
def conv(t):
    T=set(m[6] for m in PAT.finditer(t)); u,n=PAT.subn(r'loan_exclusive_read(\2) { |\3| zfin\6(\4, \5, \3) };',t)
    fs=''.join(f'fn zfin{x}(y: ptr<{x}>, a: Allocation, z: exclusive ref<read,LifetimeDomain>) -> unit {{ let e = destroy(y, z); deallocate(a, erase_slot<{x}>(e)); }}\n' for x in sorted(T))
    i=u.index('export(c) fn') if 'export(c) fn' in u else u.index('fn main'); return u[:i]+fs+u[i:],n
def chk(t):
    with tempfile.NamedTemporaryFile('w',suffix='.nl') as f:
        f.write(t); f.flush(); p=subprocess.run([K,'--check',f.name],capture_output=True,text=True)
    m=re.search(r'\[([A-Z0-9-]+)\]',p.stderr); return p.returncode,m and m[1]
def src():
    for m in(outer35,delay35,carry35):
        for w,ok,t in m.cases(): yield m.__name__,w,t
    for i in range(N):
        t=loop34.prog(S+i); yield 'loop34',S+i,t if isinstance(t,str) else t[0]
def one(x):
    g,w,t=x; u,n=conv(t); return g,w,n,chk(t),chk(u) if n else None,u
c=collections.Counter(); D=[]
with ThreadPoolExecutor(4) as p:
    for g,w,n,a,b,u in p.map(one,src()):
        k='置換え無し' if not n else '同じ受理' if a[0]==b[0]==0 else '同じ断り' if a==b else '理由だけ違う' if a[0] and b[0] else '関数だけ受理' if a[0] else '関数だけ断る'
        c[g,k]+=1
        if k in('関数だけ受理','関数だけ断る','理由だけ違う'): D.append((k,g,w,a,b,u))
for k,v in sorted(c.items()): print(k,v)
print(collections.Counter((d[0],d[3][1],d[4][1]) for d in D).most_common(8))
for d in [d for d in D if d[0]!='理由だけ違う'][:3]: print(*d[:5]); print(d[5])
