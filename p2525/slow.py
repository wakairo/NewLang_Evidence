import sys,time,subprocess,os
sys.path.insert(0,'/home/user/w/c13/f2516')
exec(open('/home/user/w/c13/f2516/exitmut.py').read().split("if __name__=='__main__': exec")[0])
from concurrent.futures import ThreadPoolExecutor
C=sys.argv[3]; os.makedirs('/tmp/slow',exist_ok=True)
def go(s):
    p=f'/tmp/slow/{s}.nl'; open(p,'w').write(loopmut.gen(s)); t0=time.time()
    try: subprocess.run([C,'--check',p],capture_output=True,timeout=20)
    except subprocess.TimeoutExpired: return s,20
    d=time.time()-t0
    if d<1: os.remove(p)
    return s,round(d,1)
with ThreadPoolExecutor(3) as ex:
    r=list(ex.map(go,range(int(sys.argv[1]),int(sys.argv[2]))))
print(sum(d for _,d in r),[x for x in r if x[1]>=1])
