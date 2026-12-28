"""Verdict and diagnostics against main; C where asked. cmpl.py LIST OUT MAIN BIN... (paths in LIST)"""
import subprocess,sys,collections,re
from concurrent.futures import ThreadPoolExecutor
fs=open(sys.argv[1]).read().split(); bins=sys.argv[3:]
def r(b,f):
    try: p=subprocess.run([b,'--check',f],capture_output=True,timeout=120)
    except subprocess.TimeoutExpired: return 'timeout',b'',b''
    return p.returncode,b'\n'.join(sorted(set(p.stderr.split(b'\n')))),re.sub(rb'[0-9a-f]{32,64}',b'H',p.stdout)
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
