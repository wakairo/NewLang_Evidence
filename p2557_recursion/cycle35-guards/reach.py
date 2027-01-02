"""reach.py TRAP...: which programs reach the guard"""
import sys,json,glob,subprocess,os,tempfile,collections
from concurrent.futures import ThreadPoolExecutor
L=[]
for f in '012': L+=json.load(open(f'/tmp/q/corp/{f}.json'))
L+=[('repo:'+os.path.basename(f),open(f).read()) for f in sorted(glob.glob('/tmp/q/corp/r/*.nl'))]+[('h:'+os.path.basename(f),open(f).read()) for f in sorted(glob.glob('/tmp/q/h/*.nl'))]
D=tempfile.mkdtemp(dir='/dev/shm')
for i,(n,t) in enumerate(L): open(f'{D}/{i}.nl','w').write(t)
with ThreadPoolExecutor(4) as x:
    for k in sys.argv[1:]:
        r=list(x.map(lambda i:subprocess.run(['/tmp/q/m/'+k,'--check',f'{D}/{i}.nl'],capture_output=True,text=True),range(len(L))))
        H=sorted((len(t),n,q.returncode) for (n,t),q in zip(L,r) if 'GUARD-REACHED' in q.stderr); print(k,len(H),H[:5],flush=True)
subprocess.run(['rm','-r',D])
