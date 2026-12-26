"""verdicts of every generated input, corpus.py style (exit, first code) with each compiler"""
import glob,os,collections,json,subprocess,re,sys
from concurrent.futures import ThreadPoolExecutor
W='/tmp/w/926f45df/'
nl={open(f,'rb').read() for f in glob.glob(W+'tests/**/*.nl',recursive=True)}|{open(f,'rb').read() for f in glob.glob(W+'docs/**/*.nl',recursive=True)}|{open(f,'rb').read() for f in glob.glob(W+'evidence/**/*.nl',recursive=True)}
C=sys.argv[1:]
D={}
for cap in ('capA','capB'):
    d=f'/tmp/w/{cap}/'
    for l in glob.glob(d+'log-*'):
        for x in open(l):
            k=x.split()[0]; p=d+k+'.nl'
            if not os.path.exists(p): continue
            b=open(p,'rb').read()
            if b in nl: continue
            z=D.setdefault(b,{'path':p,'A':set(),'B':set(),'n':len(b)}); z[cap[-1]].add(os.path.basename(l)[4:])
print(len(D),flush=True)
def ob(c,p):
    try: q=subprocess.run([c,p],stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,timeout=60)
    except subprocess.TimeoutExpired: return [99,'-']
    m=re.search(rb'\[([A-Z0-9-]+)\]',q.stderr); return [q.returncode,m[1].decode() if m else '-']
L=list(D.values())
with ThreadPoolExecutor(4) as e: R=list(e.map(lambda z:[ob(c,z['path']) for c in C],L))
json.dump([[z['path'],sorted(z['A']),sorted(z['B']),z['n'],r] for z,r in zip(L,R)],open('/tmp/s14/obs.json','w'))
print(collections.Counter((r[0]==r[1],r[0][0],r[1][0]) for r in R))
