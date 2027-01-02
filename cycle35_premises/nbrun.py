"""nbrun.py NORMAL NOBODY LIST STRIDE OUT: verdict by --check and by the C, with the bodies and without."""
import sys,subprocess,collections,json,re
from concurrent.futures import ThreadPoolExecutor
A,B,lst,k,out=sys.argv[1:]; I=[l.strip() for l in open(lst)][::int(k)]
def run(b,a,f):
    try: p=subprocess.run([b,*a,f],capture_output=True,timeout=60)
    except subprocess.TimeoutExpired: return 99,b'',b''
    return p.returncode,p.stdout,p.stderr
def why(e):
    m=re.search(rb'(?:error|unsupported|precision)[^\[]*\[([A-Z0-9-]+)\]: ([^\n]*)',e); return (m[1].decode(),m[2].decode(errors='replace')[:70]) if m else ('?',e[-80:].decode(errors='replace'))
def one(f):
    a=run(A,['--check'],f); b=run(B,['--check'],f); r={'f':f,'c':[a[0],b[0]]}
    if a[0]==0 and b[0]: r['why']=why(b[2])
    if a[0]==0 and b[0]==0:
        x=run(A,[],f); y=run(B,[],f); r['e']=[x[0],y[0],x[1]==y[1]]
        if x[0]==0 and y[0]: r['ewhy']=why(y[2])
    if a[0]==3 and b[0]==3: r['same']=a[2]==b[2]
    return r
T=collections.Counter(); W=collections.Counter(); X=collections.Counter(); ex={}
with ThreadPoolExecutor(4) as E, open(out,'w') as o:
    for r in E.map(one,I):
        o.write(json.dumps(r,ensure_ascii=False)+'\n'); T['check %s>%s'%tuple(r['c'])]+=1
        if 'why' in r: W[tuple(r['why'])]+=1; ex.setdefault(tuple(r['why']),r['f'])
        if 'e' in r: T['C %s>%s same=%s'%tuple(r['e'])]+=1
        if 'ewhy' in r: X[tuple(r['ewhy'])]+=1; ex.setdefault(tuple(r['ewhy']),r['f'])
        if 'same' in r: T['diagnosis same=%s'%r['same']]+=1
for k_,v in sorted(T.items()): print(k_,v)
for n,C in(('CHECK',W),('C',X)):
    print(n); [print('  ',v,*k_,'|',ex[k_]) for k_,v in C.most_common(45)]
