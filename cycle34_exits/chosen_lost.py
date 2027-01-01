import sys; sys.argv=['x']; sys.path.insert(0,'/home/user/f2/f2665')
import chosen as C, subprocess
from concurrent.futures import ThreadPoolExecutor
import tempfile,os
K=os.environ.get('K','s16')
def one(x):
    f=tempfile.mktemp('.nl'); open(f,'w').write(x[3]); r=[subprocess.run(['/home/user/build/'+b,'--check',f],capture_output=True,text=True) for b in('base34',K)]; os.remove(f); return x[0],x[2],r[0].returncode,r[1].returncode,r[1].stderr[-120:]
with ThreadPoolExecutor(4) as p:
    for r in p.map(one,C.gen()):
        if r[2]==0 and r[3]: print('LOST',r)
        if r[1]=='悪' and r[3]==0: print('WRONG',r)
