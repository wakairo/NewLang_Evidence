import subprocess,os,sys,time,resource,collections
from concurrent.futures import ThreadPoolExecutor
D='/tmp/w/tl/out/'; K=['/tmp/v0-b','/tmp/s8-b','/tmp/v9-b']
fs=sorted(f for f in os.listdir(D) if f.endswith('.nl') and sys.argv[1] in f)
def r(a):
    f,k=a; p=subprocess.Popen([k+'/newlangc',D+f],stdout=subprocess.PIPE,stderr=subprocess.PIPE); import threading
    o,e=[],[]; t=[threading.Thread(target=lambda h=h,l=l:l.append(h.read())) for h,l in((p.stdout,o),(p.stderr,e))]; [x.start() for x in t]; [x.join() for x in t]
    _,s,u=os.wait4(p.pid,0); p.returncode=0; return f,k,(s>>8,o[0],e[0]),u.ru_utime,u.ru_maxrss//1024
R=collections.defaultdict(dict)
with ThreadPoolExecutor(3) as x:
    for f,k,q,t,m in x.map(r,[(f,k) for f in fs for k in K]): R[f][k]=(q,t,m)
c=collections.Counter(); T=[0]*3; w=[]
for f,d in R.items():
    for i,k in enumerate(K):
        T[i]+=d[k][1]
        if i: c[k,'同じ' if d[k][0]==d[K[0]][0] else '合否違う' if d[k][0][0]!=d[K[0]][0][0] else '字が違う']+=1
    w.append((d[K[2]][1]/max(d[K[0]][1],.05),f,[round(d[k][1],2) for k in K],[d[k][2] for k in K]))
print(dict(c),'秒の計',[round(x,1) for x in T]); w.sort(reverse=True); print(*w[:5],sep='\n')
for q in w:
    if q[1] in('steps-500-2-good.nl','steps-500-3-good.nl'): print(q)
