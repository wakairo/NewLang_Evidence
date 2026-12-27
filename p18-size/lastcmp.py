import subprocess,glob,os,collections,json,re
from concurrent.futures import ThreadPoolExecutor
F=[(f,open(f,errors='replace').read()) for f in sorted(set(glob.glob('/tmp/p18/src/tests/**/*.nl',recursive=True)))+['/home/user/w/p2567/scale/%s.nl'%x for x in ('web','twice','calls-2x8','calls-3x5')]]
import sys
if len(sys.argv)>1:
    F=[]
    for f in sorted(glob.glob('/home/user/w/p2567/pub/*.jsonl')):
        for i,l in enumerate(open(f)):
            d=json.loads(l)
            if 'source' in d and i%12==0: F.append((f'{os.path.basename(f)}:{i}',d['source']))
def go(exe,mode,text,d):
    os.makedirs(d,exist_ok=True)
    for x in os.listdir(d): os.remove(f'{d}/{x}')
    open(d+'/in.nl','w').write(text)
    a=[exe,'--emit-c-library',d+'/x',d+'/in.nl'] if mode else [exe,d+'/in.nl']
    r=subprocess.run(a,capture_output=True,timeout=100)
    return r.returncode,r.stdout,r.stderr,[open(d+'/'+x,'rb').read() for x in sorted(os.listdir(d))]
sys.path.insert(0,'/tmp/p18')
from norm import norm as nt
def norm(x): return x[0],nt(x[1].decode()),x[2],[nt(b.decode(errors='replace')) for b in x[3]]
def one(a):
    i,(f,t)=a; out=[]
    for m in ([1] if 'export(c)' in t else [])+([0] if re.search(r'\bmain\b',t) else []):
        x=go('/tmp/p18/lb/newlangc',m,t,f'/tmp/p18/o/L{i}'); 
        if x[0]: out.append((m,'refused')); continue
        y=go('/tmp/p18/lastc',m,t,f'/tmp/p18/o/L{i}')
        out.append((m,'same' if x==y else 'numbers' if norm(x)==norm(y) else 'DIFF'))
        if x!=y and norm(x)!=norm(y): print(m,y[0],f,flush=True)
    subprocess.run(['rm','-rf',f'/tmp/p18/o/L{i}']); return out
c=collections.Counter()
with ThreadPoolExecutor(4) as p:
    for o in p.map(one,enumerate(F)): c.update(o)
print(len(F),c)
