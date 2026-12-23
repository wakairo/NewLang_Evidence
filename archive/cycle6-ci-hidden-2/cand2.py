# T's GCC candidate on one fault. Fast parts first, stop at the first failure.
import sys,subprocess,os,time,re
from pathlib import Path
T=Path('/tmp/h2/tree/ci/minimum'); sys.path.insert(0,str(T)); chf=os.environ.pop('CHF',None); os.environ['PYTHONDONTWRITEBYTECODE']='1'
import run
b=Path('/tmp/h2/hb'); W=int(os.environ.get('W','2')); env=dict(os.environ); t=time.time(); hits=[]
if chf: env['CHF']=chf
def part(name,code):
    p=subprocess.run([sys.executable,'-c',f'import sys; sys.path.insert(0,{str(T)!r}); from pathlib import Path\n'+code],env=env,capture_output=True,text=True)
    if p.returncode: hits.append(name); print(name,p.stdout[-300:],p.stderr[-500:])
def sweep(): part('corpus',f'from corpus import compare; compare(Path("{b}/newlangc"),{W})')
def ex(): part('examples',f'from examples import execute; execute(Path("{b}/newlangc"),"gcc-14")'); part('writers',f'import writers; writers.execute(Path("{b}/newlangc"),"gcc-14")')
def reg():
    ix=run.registrations(b); names=run.select(ix,'GCC')
    c=subprocess.run(run.command(b,ix,names,W)+(['--stop-on-failure'] if chf else []),env=env,capture_output=True,text=True)
    hits.extend(f'{x}:{k}' for x,k in re.findall(r'(\S+) \.+\s*\*\*\*(\w+)',c.stdout)); print(c.stdout[-700:])
for f in(ex,sweep,reg):
    if hits and chf: break
    f()
print('RESULT',hits or 'MISSED',round(time.time()-t))
