import subprocess,sys,os,re,collections,random
from concurrent.futures import ThreadPoolExecutor
k=sys.argv[1]; r=random.Random(5)
def run(f,**e): return subprocess.run([k,'--check',f],capture_output=True,text=True,env=dict(os.environ,LD_PRELOAD='/tmp/w/oom/f.so',**e))
for f in ('oom1.nl','oom2.nl','oom3.nl'):
    n=int(re.search(r'ALLOC (\d+)',run(f,FAILCOUNT='1').stderr)[1]); I=r.sample(range(1,n+1),min(n,1200)); c=collections.Counter()
    with ThreadPoolExecutor(4) as x:
        for q in x.map(lambda i:run(f,FAILAT=str(i)),I): m=re.search(r'\[([^\]]+)\]',q.stderr); c[(q.returncode,m[1] if m else q.stderr[:60])]+=1
    print(f,n,dict(c))
