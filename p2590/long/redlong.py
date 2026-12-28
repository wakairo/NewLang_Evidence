import subprocess,sys,os,time,re
from concurrent.futures import ThreadPoolExecutor
L=open(sys.argv[1]).read().split('\n'); out=sys.argv[2]; end=time.time()+float(sys.argv[3])
def run(v,t,i):
    p=f'/tmp/m/red/L{os.getpid()}-{i}-{v}.nl'; open(p,'w').write(t)
    q=subprocess.run(['/tmp/m/'+v,'--check',p],capture_output=True,text=True); return q.returncode,q.stderr
def ok(a):
    t,i=a
    if run('e6',t,i)[0]: return False
    r,e=run('m2',t,i); return r==3 and 'PRECISION' in e
# statements at depth 1 inside the biggest function
def groups(L):
    d=0;s=None;G=[]
    for i,l in enumerate(L):
        if d>=1 and s is None: s=i
        if d==0: s=None
        d+=l.count('{')-l.count('}')
        if d==1 and s is not None and l.rstrip().endswith(';'): G.append((s,i+1)); s=None
    return G
n=3
with ThreadPoolExecutor(4) as ex:
  k=8
  while k>=1 and time.time()<end:
    G=groups(L); C=[(G[a][0],G[min(a+k,len(G))-1][1]) for a in range(0,len(G),k)][::-1]; hit=False
    for j in range(0,len(C),4):
        if time.time()>end: break
        T=[L[:a]+L[b:] for a,b in C[j:j+4]]
        r=list(ex.map(ok,[('\n'.join(t),i) for i,t in enumerate(T)]))
        if any(r):
            L=T[r.index(True)]; open(out,'w').write('\n'.join(L)); hit=True; print(k,len(L),flush=True); break
    if not hit: k//=2
