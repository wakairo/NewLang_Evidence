"""verdict.py BASE NEW: every .nl of both clones, and every public program.
The flag may only add text after the text of BASE, for a refused program."""
import subprocess,sys,hashlib,os,json,glob,tempfile,time,collections
from concurrent.futures import ThreadPoolExecutor
A,B=sys.argv[1:3]
seen={}
for r in ('/home/user/NewLang_Compiler','/home/user/NewLang_Evidence'):
    for d,ds,fs in os.walk(r):
        ds[:]=[x for x in ds if x!='.git']
        for f in fs:
            if f.endswith('.nl'):
                t=open(os.path.join(d,f),'rb').read()
                seen.setdefault(hashlib.sha1(t).digest(),t)
for f in glob.glob('/tmp/w76/pub/*.jsonl'):
    for l in open(f):
        d=json.loads(l)
        if 'source' in d:
            t=d['source'].encode(); seen.setdefault(hashlib.sha1(t).digest(),t)
def run(c,t):
    s=time.monotonic()
    try: q=subprocess.run(c+['/dev/stdin'],input=t,capture_output=True,timeout=300)
    except subprocess.TimeoutExpired: return ('T',b'',b'',300)
    return q.returncode,q.stdout,q.stderr,time.monotonic()-s
def one(t):
    a=run([A],t); b=run([B],t); c=run([B,'--errors=some'],t); return t,a,b,c
n=collections.Counter(); T=[0,0,0]; worst=(0,b'')
with ThreadPoolExecutor(4) as ex:
    for t,a,b,c in ex.map(one,seen.values()):
        n['programs']+=1
        if n['programs']%2000==0: print(dict(n),file=sys.stderr,flush=True)
        n['accepted']+=a[0]==0; n['refused3']+=a[0]==3
        if a[:3]!=b[:3]: n['DIFFERENT']+=1; print('DIFF',t[:300],a[:3],b[:3])
        if a[:2]!=c[:2] or not c[2].startswith(a[2]) or (a[0]!=3 and a[2]!=c[2]):
            n['FLAG DIFFERENT']+=1; print('FLAG',a[0],c[0],a[2][:200],c[2][-300:]); open(f'/tmp/w/flag{n["FLAG DIFFERENT"]}.nl','wb').write(t)
        if a[0]==3:
            k=c[2].count(b': error('); n['findings']+=k; n['more than one']+=k>1
            n['left']+=b'is not checked further' in c[2]
            T[1]+=a[3];T[2]+=c[3]
            if c[3]>worst[0]: worst=(c[3],t)
print(dict(n)); print('refused: seconds before, with the flag',T[1:],'worst',worst[0]); open('/tmp/w/worst.nl','wb').write(worst[1])
