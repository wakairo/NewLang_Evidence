import sys,subprocess,os,time,re
sys.path.insert(0,'/tmp/hf/tree/ci/minimum'); 
import run,examples
from pathlib import Path
b=Path('/tmp/hf/hb'); t=time.time()
env=dict(os.environ); chf=os.environ.pop('CHF',None)
ix=run.registrations(b); names=run.select(ix,'GCC')
stop=[] if chf is None else ['--stop-on-failure']
# short examples first
p=subprocess.run([sys.executable,'/tmp/hf/tree/ci/minimum/examples.py',str(b/'newlangc'),'gcc-14'],env=env,capture_output=True,text=True)
print(p.stdout[-300:],p.stderr[-600:]); hits=['examples'] if p.returncode else []
if not hits or chf is None:
    c=subprocess.run(run.command(b,ix,names,int(os.environ.get("W","4")))+stop,env=env,capture_output=True,text=True)
    f=re.findall(r'(\S+) \.+\*\*\*(\w+)',c.stdout); print(c.stdout[-1500:]); hits+=[f'{a}:{k}' for a,k in f]
print('RESULT',hits or 'MISSED',round(time.time()-t))
