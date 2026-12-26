# Cを出す時に確保を1つ失敗させ、終了0なのに、出たCがいつもと違う例を探す。  python3 oomemit.py oom.so newlangc 例の置き場 例の数 点の数
import sys,os,subprocess,random,tempfile,re,collections
from concurrent.futures import ThreadPoolExecutor
so,K,P,A,N=sys.argv[1],sys.argv[2],sys.argv[3],int(sys.argv[4]),int(sys.argv[5]); fs=[f for f in sorted(os.listdir(P)) if f.endswith('.nl')]; random.Random(9).shuffle(fs)
def go(f,d,**e):
    q=subprocess.run([K,'--emit-c17-to',d+'/o.c',P+'/'+f],capture_output=True,text=True,env={**os.environ,**e}); o=d+'/o.c'; t=open(o).read() if os.path.exists(o) else None
    if t is not None: os.remove(o)
    return q,t
def one(f):
    with tempfile.TemporaryDirectory() as d:
        q,t=go(f,d)
        if q.returncode or t is None: return None
        n=int(re.search(r'@@(\d+)',go(f,d,LD_PRELOAD=so,COUNT='1')[0].stderr)[1]); r=[]
        for i in random.Random(f).sample(range(1,n+1),min(n,N)):
            z,u=go(f,d,LD_PRELOAD=so,FAIL_AT=str(i)); r.append((i,z.returncode,'同じC' if u==t else 'Cなし' if u is None else '違うC'))
        return f,r
c=collections.Counter(); n=0
with ThreadPoolExecutor(4) as ex:
    for x in ex.map(one,fs[:A*6]):
        if not x or n>=A: continue
        n+=1
        for i,rc,w in x[1]:
            c[rc,w]+=1
            if rc<0 or (rc==0 and w!='同じC') or (rc and w!='Cなし'): print('!!!',x[0],i,rc,w)
print(n,dict(c))
