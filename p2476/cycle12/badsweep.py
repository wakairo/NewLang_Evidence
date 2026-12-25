import importlib,sys,collections,concurrent.futures as cf,os
import ret2,ret3,hole2
from ret import run
import ret as R
def one(job):
    tag,t=job
    import subprocess,re,threading
    f=f'/tmp/w/bs_{threading.get_ident()}.nl';open(f,'w').write(t);o=[]
    for m in'013':
        p=subprocess.run(['/tmp/w/nl','--check',f],capture_output=True,text=True,env=dict(os.environ,NLPROTO=m));o.append((re.findall(r'\[([A-Z][A-Z0-9-]+)\]:',p.stderr) or ['ok'])[0])
    os.remove(f);return tag,o
J=[]
for kind in('mix','call','if','flat'):
    for n in(1,4,5,6,8):
        for bad,sw in((0,0),(1,0),(1,1)):
            J.append((('rel',kind,n,'BAD' if bad else 'good'),ret2.make(n,bad,kind,rel=True,swap=sw)))
            J.append((('abs',kind,n,'BAD' if bad else 'good'),ret2.make(n,bad,kind,swap=sw)))
            J.append((('sym',kind,n,'BAD' if bad else 'good'),ret3.make(n,bad,kind,rel=True,swap=sw)))
            J.append((('sub',kind,n,'BAD' if bad else 'good'),hole2.prog(n,bad,kind,sw)))
with cf.ThreadPoolExecutor(4) as ex:R=list(ex.map(one,J))
C=collections.Counter((t[0],t[1],t[3],n4:='n<=4' if t[2]<=4 else 'n>4',*('ok' if x=='ok' else 'no' for x in o)) for t,o in R)
for k,v in sorted(C.items()):print(*k,v)
