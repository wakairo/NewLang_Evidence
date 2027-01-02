import sys,re,subprocess,collections
sys.path.insert(0,'/tmp/v37/t/archive/cycle36-sets'); C=sys.argv[1]; seed,count=int(sys.argv[2]),int(sys.argv[3]); sys.argv=['x','--loops'] if len(sys.argv)>4 else ['x']
import makers
from concurrent.futures import ThreadPoolExecutor
P=[makers.make(seed+i) for i in range(count)]
def ck(i):
    q=subprocess.run([C,'--check','/dev/stdin'],input=P[i][0],capture_output=True,text=True); return q.returncode,q.stderr
R=[i for i in range(count) if not P[i][1]]
with ThreadPoolExecutor(4) as e: A=list(e.map(ck,R))
g=collections.defaultdict(list)
for i,(r,s) in zip(R,A):
    if not r: continue
    l=s.splitlines()[0]; m=re.search(r':(\d+):(\d+)-\S+ error.*?\[([A-Z0-9-]+)\]: ?(.*)',l)
    t=P[i][0].split('\n'); ln,co=int(m[1]),int(m[2]); w='go' if 'export(c)' in t[ln-1] else 'make' if 'fn make' in t[ln-1] else 'fn'
    at=re.sub(r'\d+','#',t[ln-1].encode()[co-1:co+13].decode(errors='ignore'))
    g[m[3],m[4][:90],w,at].append((len(P[i][0]),seed+i))
print('right',len(R),'refused',sum(map(len,g.values())))
for k,v in sorted(g.items(),key=lambda x:-len(x[1]))[:22]: print(len(v),k,sorted(v)[:3])
live=lambda i:any(10<=v<=16 for v in P[i][2])
d=collections.Counter()
for k,v in g.items():
    for _,s in v: d[k[0],k[2],'end reached' if live(s-seed) else 'end never reached']+=1
for k,v in d.most_common(): print(v,k)
print([ (k[0],sorted(x for x in v if live(x[1]-seed))[:4]) for k,v in g.items() if k[2]=='go'])
