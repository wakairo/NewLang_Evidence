import subprocess,sys,re,collections,json,time
from concurrent.futures import ThreadPoolExecutor
F=sorted(l.strip() for l in open(sys.argv[1])); B=sys.argv[2:]
def r(b,f):
    d=f.rsplit('/',1)[0]; t=time.time()
    try:q=subprocess.run([b,'--check',f],capture_output=True,text=True,errors='replace',timeout=60,cwd=d)
    except subprocess.TimeoutExpired:return('TIMEOUT',60)
    m=re.search(r'\[([A-Z0-9-]+)\]',q.stderr+q.stdout)
    return('OK' if q.returncode==0 else (m[1] if m else 'rc%d'%q.returncode),time.time()-t)
with ThreadPoolExecutor(4) as ex: R=list(ex.map(lambda f:[r(b,f) for b in B],F))
print('n',len(F),'accepted',[sum(x[i][0]=='OK' for x in R) for i in range(len(B))],'secs',[round(sum(x[i][1] for x in R),1) for i in range(len(B))])
for f,x in zip(F,R):
    if len({y[0]=='OK' for y in x})>1: print(f.replace('/tmp/in/advisor-probes/',''),[y[0] for y in x])
