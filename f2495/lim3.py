import rng,re,os,sys,collections
from lib import *
def j(it):
    n,s=it; p=f'r/z{os.getpid()}{n.replace("/","")}.nl'; open(p,'w').write(s); r=run([F,'--check',p],timeout=40); os.remove(p); return n,r.returncode,(re.search(r'\[([\w-]+)\]',r.stderr) or [0,r.stderr[:40]])[1]
KEEP=('cell-store','loop-param','join-cross','two-calls','sub-count','difference')
C={k:v for k,v in rng.cases().items() if 'wit' not in k and k.split('/')[0] in KEEP}
with cf.ThreadPoolExecutor(4) as ex: R=list(ex.map(j,C.items()))
print(rng.SZ,dict(collections.Counter((n.split('/')[1],a,b) for n,a,b in R)))
