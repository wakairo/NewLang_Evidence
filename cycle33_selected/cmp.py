# compare check + emit of two compilers over the corpus (codes, first diagnostic, generated C)
import sys,subprocess,os,tempfile,hashlib,re,time,concurrent.futures as F
A,B=sys.argv[1:3]; files=[l.strip() for l in open(sys.argv[3])]
def run(c,f):
    d=tempfile.mkdtemp(); o=d+'/o.c'; r=[]
    for a in (['--check',f],['--emit-c17-to',o,f]):
        t=time.time()
        try: p=subprocess.run([c]+a,capture_output=True,text=True,errors='replace',timeout=60); m=re.search(r'\[([A-Z0-9-]+)\]',p.stderr); r.append((p.returncode,m.group(1) if m else ''))
        except subprocess.TimeoutExpired: r.append((99,'TIMEOUT'))
        r.append(round(time.time()-t,2))
    h=hashlib.sha256(open(o,'rb').read()).hexdigest()[:12] if os.path.exists(o) else ''
    subprocess.run(['rm','-rf',d]); return r[0],r[2],h,r[1]+r[3]
import json
K='/tmp/cmpcache-'+hashlib.sha256((A+sys.argv[3]).encode()).hexdigest()[:8]+'.json'
try: old=json.load(open(K))
except Exception: old={}
key=lambda f: f+hashlib.sha256(open(f,'rb').read()).hexdigest()[:12]
def one(f):
    k=key(f)
    if k not in old: old[k]=run(A,f)
    a=old[k]; return f,(tuple(a[0]),tuple(a[1]),a[2],a[3]),run(B,f)
tot=[0,0]; same=0; cd=0
with F.ThreadPoolExecutor(4) as ex:
    for f,a,b in ex.map(one,files):
        tot[0]+=a[3]; tot[1]+=b[3]
        if a[:2]!=b[:2]: print('DIFF',f,a[:2],b[:2],flush=True)
        else: same+=1; cd+=a[2]!=b[2]
        if b[3]>1 and b[3]>1.3*a[3]: print('SLOW',f,a[3],b[3])
print('same',same,'of',len(files),'C text differs',cd,'time',tot)
json.dump(old,open(K,'w'))
