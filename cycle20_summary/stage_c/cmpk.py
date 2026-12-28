"""Verdict, diagnostics and C of compilers against main. Usage: cmpk.py LIST OUT BIN..."""
import subprocess,sys,re,collections,time
from concurrent.futures import ThreadPoolExecutor
fs=open(sys.argv[1]).read().split(); bins=sys.argv[3:]
def r(b,f):
    t=time.time()
    try: p=subprocess.run([b,'--errors=some',f],capture_output=True,timeout=300)
    except subprocess.TimeoutExpired: return ('timeout',b'',b'',300)
    return p.returncode,p.stderr,re.sub(rb'[0-9a-f]{32,64}',b'H',p.stdout),time.time()-t
def g(f): return f,[r(b,f) for b in ['m20/newlangc']+bins]
T=collections.defaultdict(collections.Counter); O=open(sys.argv[2],'w')
with ThreadPoolExecutor(4) as x:
    for f,R in x.map(g,fs):
        a=R[0]; T['main']['time']+=a[3]; T['main']['time refused' if a[0] else 'time accepted']+=a[3]
        for b,o in zip(bins,R[1:]):
            k='same' if o[:3]==a[:3] else 'lost' if a[0]==0!=o[0] else 'new' if o[0]==0!=a[0] else 'diagnostic' if o[1]!=a[1] else 'C'
            T[b][k]+=1; T[b]['time']+=o[3]; T[b]['time refused' if a[0] else 'time accepted']+=o[3]
            if k!='same': O.write(f'{b} {k} {f} {a[0]} {o[0]} | {a[1][:200]} | {o[1][:200]}\n')
for k,v in T.items(): print(k,{i:round(j,1) for i,j in v.items()})
