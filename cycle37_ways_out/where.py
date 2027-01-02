import sys,re,subprocess,collections
sys.path.insert(0,'/tmp/v37/t/archive/cycle36-sets'); B,seed,count,code=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; sys.argv=['x']
import makers
from concurrent.futures import ThreadPoolExecutor
def one(s):
    t,bad,out,_=makers.make(s)
    if bad: return
    q=subprocess.run([B,'--check','/dev/stdin'],input=t,capture_output=True,text=True)
    if q.returncode==0 or code not in q.stderr: return
    T=q.stderr.split(': error')[0]; w=[x for x in re.findall(r'@\d+:\w+',q.stderr)]
    d=re.search(r':(\d+):\d+-\S+ error',q.stderr); ty=re.search(r'-> (\w+)',t.split('\n')[int(d[1])-1])[1]
    return ty,tuple(dict.fromkeys(w[-6:])),len(t),s
with ThreadPoolExecutor(4) as e: r=[x for x in e.map(one,range(seed,seed+count)) if x]
g=collections.defaultdict(list)
for ty,w,n,s in r: g[ty,w].append((n,s))
for k,v in sorted(g.items(),key=lambda x:-len(x[1]))[:25]: print(len(v),k,[x[1] for x in sorted(v)[:3]])
