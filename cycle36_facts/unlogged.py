import subprocess,collections,sys
from concurrent.futures import ThreadPoolExecutor
F=[l.strip() for l in open('/tmp/t92.abs') if l.strip()]
def one(f):
    q=subprocess.run(['/tmp/v36/ux','--check',f],capture_output=True,text=True,timeout=100,errors='replace'); E=q.stderr.split('\n')
    return f,q.returncode,collections.Counter(l.split()[0] for l in E if l[:1]=='X' and l.split()[0] in('XSAME','XLOGGED','XUNLOGGED','XUNKNOWN')),[l for l in E if l.startswith('XUNLOGGED')][:2]
R=list(ThreadPoolExecutor(4).map(one,F)); C=collections.Counter(); [C.update(r[2]) for r in R]; print(len(R),C); B=[r for r in R if r[3]]; print('programs',len(B),'accepted',sum(r[1]==0 for r in B))
for r in B[:25]: print(r[0],r[1],r[3])
