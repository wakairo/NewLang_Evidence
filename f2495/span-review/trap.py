import sys,subprocess,time,tempfile,os; sys.path.insert(0,'/tmp/w'); import alias,collections
from concurrent.futures import ThreadPoolExecutor as T
t=time.time(); n=collections.Counter()
def one(j):
    if time.time()-t>70: return None
    d=tempfile.mkdtemp(dir='/tmp/w/r'); p=d+'/x.nl'
    if isinstance(j,int): open(p,'w').write(alias.gen(j)[0])
    else: p='/tmp/cand/'+j
    try: q=subprocess.run(['/tmp/b5a/trap','--emit-c17-to',d+'/x.c',p],capture_output=True,text=True,timeout=60)
    except subprocess.TimeoutExpired: return 'timeout'
    finally: subprocess.run(['rm','-rf',d])
    o=q.stdout+q.stderr
    return 'TRAP/CRASH '+str(j) if q.returncode<0 or 'Sanitizer' in o or 'runtime error' in o else ('emitted' if q.returncode==0 else 'refused')
import random; nl=[l.strip() for l in open('/tmp/w/nl.txt')]; random.Random(1).shuffle(nl)
jobs=[x for z in zip(range(70000,72400),nl) for x in z]
with T(4) as ex:
    for r in ex.map(one,jobs): n[r]+=1
print(n)
