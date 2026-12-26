import json,os,resource,subprocess,sys
from multiprocessing import Pool
def one(a):
    s,e=a; x=resource.getrusage(resource.RUSAGE_CHILDREN).ru_utime
    q=subprocess.run(['/tmp/m/c2/newlangc','--check','/dev/stdin'],input=s,capture_output=True,text=True,env=dict(os.environ,MEM_OUT='1',**e))
    m=([l for l in q.stderr.splitlines() if l.startswith('MEM')] or ['MEM looks 0 hits 0 most 0KB'])[0].split()
    return resource.getrusage(resource.RUSAGE_CHILDREN).ru_utime-x,int(m[2]),int(m[4]),int(m[6][:-2])
Z=[json.loads(l)['source'] for l in open('/tmp/m/top.jsonl')][::2]
with Pool(4) as p:
  for e in ({'MK':'0'},{'MK':'256','MS':'1','MN':'1024'},{'MK':'256','MS':'0','MN':'1024'},{'MK':'256','MS':'0','MN':'65536'}):
    r=p.map(one,[(z,e) for z in Z],1); print(e,'sum %.1f max %.2f looks %d hits %d most %d KB'%(sum(x[0] for x in r),max(x[0] for x in r),sum(x[1] for x in r),sum(x[2] for x in r),max(x[3] for x in r)),flush=True)
