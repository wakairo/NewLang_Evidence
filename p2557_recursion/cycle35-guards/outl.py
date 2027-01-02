"""Endings moved into functions: the answer must stay. destroy(Y, x) + deallocate(A, erase_slot) -> fin(Y, A, x)"""
import sys,re,json
sys.argv=['x']; exec(open('/tmp/q/diffm.py').read().split('D=tempfile')[0])
import tempfile
R=re.compile(r'let (\w+) = loan_exclusive_read\((\w+)\) \{ \|(\w+)\| destroy\(([\w@]+), \3\) \};(\s*)deallocate\((\w+), erase_slot<(\w+)>\(\1\)\)')
Z='exclusive ref<read,LifetimeDomain>'
NEW='/tmp/b/r/newlangc'
def conv(t):
    T=set(); n=[0]
    def f(m):
        T.add(m[7]); n[0]+=1
        return f'loan_exclusive_read({m[2]}) {{ |{m[3]}| zz_{m[7]}({m[4]}, {m[6]}, {m[3]}) }}'
    u=R.sub(f,t)
    if not n[0]: return None
    return u+'\n'+''.join(f'fn zz_{x}(y: ptr<{x}>, a: Allocation, z: {Z}) -> unit {{ let e = destroy(y, z); deallocate(a, erase_slot<{x}>(e)) }}\n' for x in sorted(T))
P=[(n,t,conv(t)) for n,t in L]; P=[p for p in P if p[2]]; print(len(L),'programs,',len(P),'with an ending moved')
D=tempfile.mkdtemp(dir='/dev/shm')
def one(i):
    n,t,u=P[i]; r=[]
    for j,x in enumerate((t,u)):
        p=f'{D}/{i}_{j}.nl'; open(p,'w').write(x)
        for mode in (['--check'],['--emit-c-library',p+'out']):
            try: q=subprocess.run([NEW,*mode,p],capture_output=True,text=True,timeout=60)
            except subprocess.TimeoutExpired: r.append('TIMEOUT'); continue
            m=re.search(r'\[([A-Z0-9-]+)\]',q.stderr); r.append('ok' if q.returncode==0 else m[1] if m else 'CRASH')
    return r
with ThreadPoolExecutor(3) as x: A=list(x.map(one,range(len(P))))
C=collections.defaultdict(list)
for i,(a,b,c,d) in enumerate(A):
    C['check '+('same' if a==c else f'{a} -> {c}')].append((len(P[i][2]),i)); C['C '+('same' if b==d else f'{b} -> {d}')].append((len(P[i][2]),i))
for k,v in sorted(C.items()): print(k,len(v),[P[i][0] for _,i in sorted(v)[:3]] if 'same' not in k else '')
print('accepted',sum(a=='ok' for a,*_ in A)); json.dump([(P[i],A[i]) for i in range(len(P)) if A[i][0]!=A[i][2] or A[i][1]!=A[i][3]],open('/tmp/q/outl.json','w'))
subprocess.run(['rm','-r',D])
