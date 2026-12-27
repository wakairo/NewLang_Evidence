# compare two compilers on every program: verdict, diagnostic, C
import subprocess,sys,os,hashlib,glob,json,time
from concurrent.futures import ThreadPoolExecutor
A,B=sys.argv[1:3]; files=sorted(glob.glob(sys.argv[3])); env2=dict(os.environ); 
for kv in sys.argv[4:]: k,v=kv.split('=',1); env2[k]=v
def run(b,f,e,chk):
    o=f'/tmp/w/out/{os.path.basename(f)}.{os.path.basename(b)}'
    e=dict(e); e['NLB_OUT']=o
    t=time.time()
    try: r=subprocess.run([f'{b}/newlangc']+(['--check'] if chk else [])+[f],capture_output=True,timeout=120,env=e)
    except subprocess.TimeoutExpired: return ('TO','','',120,{})
    t=time.time()-t
    try: j=json.load(open(o)); os.unlink(o)
    except Exception: j={}
    return (r.returncode,r.stderr.decode('utf8','replace').strip().split('\n')[0],norm(r.stdout),t,j)
import re
def norm(b):
    out=[]
    for part in b.split(b'\n}\n'):
        m={}
        out.append(re.sub(rb'nl_local_\d+',lambda x:m.setdefault(x.group(),b'L%d'%len(m)),part))
    return hashlib.sha1(b'}'.join(out)).hexdigest()[:10]
def one(f):
    chk=False
    return f,run(A,f,os.environ,chk),run(B,f,env2,chk)
os.makedirs('/tmp/w/out',exist_ok=True)
with ThreadPoolExecutor(4) as ex: R=list(ex.map(one,files))
ok=lambda r:r[0]==0
def st(r): return 'accept' if r[0]==0 else ('noC' if 'C17' in r[1] or 'V0-' in r[1] else 'reject')
from collections import Counter
print(Counter((st(a),st(b)) for _,a,b in R))
print('C differs',sum(ok(a) and ok(b) and a[2]!=b[2] for _,a,b in R),'diag differs',sum(not ok(a) and not ok(b) and a[1]!=b[1] for _,a,b in R))
for k in ('bodies','clones','hits','retries'): print(k,sum(a[4].get(k,0) for _,a,b in R),sum(b[4].get(k,0) for _,a,b in R))
print('files with hits',sum(b[4].get('hits',0)>0 for _,a,b in R),'with retries',sum(b[4].get('retries',0)>0 for _,a,b in R))
print('sec',round(sum(a[3] for _,a,b in R),1),round(sum(b[3] for _,a,b in R),1),'max',max(a[3] for _,a,b in R),max(b[3] for _,a,b in R))
json.dump([(f,a,b) for f,a,b in R],open(os.environ.get('OUT','/tmp/w/cmp.json'),'w'))
