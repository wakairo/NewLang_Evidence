import subprocess,os,sys,tempfile,collections
from concurrent.futures import ThreadPoolExecutor
src,opts=sys.argv[1],sys.argv[2:]
def go(at,show=False):
    with tempfile.TemporaryDirectory() as d:
        e=dict(os.environ,LD_PRELOAD=os.environ["OOM_SO"],AT=str(at)); 
        if show: e["SHOW"]="1"
        p=subprocess.run([os.environ["NEWLANGC"],*[o.replace("OUT",d+"/x") for o in opts],src],env=e,capture_output=True,text=True)
        return at,p.returncode,p.stderr,len(os.listdir(d))
t=int(go(-1,True)[2].split()[-1]); step=max(1,t//2500)
ats=list(range(1,t+1,step)); print(t,"allocations, step",step)
with ThreadPoolExecutor(4) as x: R=list(x.map(go,ats))
print(collections.Counter((r[1],r[3]) for r in R)); print([r for r in R if r[1]<0 or r[1]==0][:5])
