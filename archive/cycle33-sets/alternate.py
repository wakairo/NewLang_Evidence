# alternating: each program by every version, one after the other, K rounds; the smallest time of each
import sys,random,os,subprocess,pathlib,collections,resource
from concurrent.futures import ThreadPoolExecutor
V=sys.argv[1].split(','); K=2; rows=[l.rstrip('\n').split('\t') for l in open('/tmp/t33/base5q.tsv')]
idx={}
for root in('/tmp/t21/sets','/tmp/t20/C'):
    for p in pathlib.Path(root).rglob('*.nl'): idx[(p.parent.name,p.stem)]=p
R=[(float(r[-2]),idx.get((r[0].split('/')[-1],r[1]))) for r in rows]; miss=sum(p is None for _,p in R); R=[r for r in R if r[1]]; R.sort(key=lambda r:-r[0])
heavy=[p for s,p in R if .5<=s<4][:24]; rng=random.Random(7); mid=rng.sample([p for s,p in R if .05<=s<.5],150); light=rng.sample([p for s,p in R if s<.05],600)
def t(v,p):
    q=subprocess.Popen(['/tmp/s19/'+v,'--check',str(p)],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); _,_,u=os.wait4(q.pid,0); q.returncode=0; return u.ru_utime+u.ru_stime
def one(p): 
    b={v:9e9 for v in V}
    for k in range(K):
        for v in (V if k%2==0 else V[::-1]): b[v]=min(b[v],t(v,p))
    return b
print('not found',miss)
for n,S in(('heavy',heavy),('mid',mid),('light',light)):
    with ThreadPoolExecutor(3) as x: B=list(x.map(one,S))
    T={v:sum(b[v] for b in B) for v in V}; print(n,len(S),{v:round(T[v],2) for v in V},'x',[round(T[v]/T[V[0]],3) for v in V],'worst',max(b[V[-1]]/max(b[V[0]],.02) for b in B),flush=True)
