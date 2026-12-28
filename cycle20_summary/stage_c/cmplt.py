"""Verdict and diagnostics against main; C where asked. cmpl.py LIST OUT MAIN BIN... (paths in LIST)"""
import time,subprocess,sys,collections,re
from concurrent.futures import ThreadPoolExecutor
fs=open(sys.argv[1]).read().split(); bins=sys.argv[3:]
def r(b,f):
    t0=time.time()
    try: p=subprocess.run([b,'--errors=some',f],capture_output=True,timeout=120)
    except subprocess.TimeoutExpired: return 'timeout',b'',b''
    r.t[(b,f)]=time.time()-t0
    return p.returncode,p.stderr,re.sub(rb'[0-9a-f]{32,64}',b'H',p.stdout)
r.t={}
def g(f): return f,[r(b,f) for b in bins]
T=collections.defaultdict(collections.Counter); O=open(sys.argv[2],'w')
with ThreadPoolExecutor(4) as x:
    for f,R in x.map(g,fs):
        a=R[0]
        for b,o in zip(bins[1:],R[1:]):
            k='same' if o==a else 'lost' if a[0]==0!=o[0] else 'new' if o[0]==0!=a[0] else 'entry' if a[0]!=o[0] else 'diagnostic' if o[1]!=a[1] else 'C'
            T[b][k]+=1
            if k!='same': O.write(f'{b} {k} {f} {a[0]} {o[0]} | {a[1][:200]} | {o[1][:200]}\n'); O.flush()
for k,v in T.items(): print(k,dict(v))
A,B=bins[:2]; print('total',round(sum(v for (b,f),v in r.t.items() if b==A),1),round(sum(v for (b,f),v in r.t.items() if b==B),1))
w=sorted(((r.t.get((B,f),120)-r.t.get((A,f),120),f) for f in fs),reverse=True)[:8]
for d,f in w: print(round(d,2),round(r.t.get((A,f),120),2),f)
