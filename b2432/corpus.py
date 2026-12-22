import subprocess,glob,sys,os,hashlib,collections
from concurrent.futures import ThreadPoolExecutor
fs=sorted(glob.glob('/tmp/p2432/tests/**/*.nl',recursive=True)); print(len(fs))
def go(b,f,r):
    try: q=subprocess.run([b,f],capture_output=True,env=dict(os.environ,NL_PROTO_REPR=r),timeout=50)
    except subprocess.TimeoutExpired: return ('T',b'',b'')
    return q.returncode,q.stdout,q.stderr
def one(f): return f,go('/tmp/b0/newlangc',f,'0'),go('/tmp/b2/newlangc',f,'0'),go('/tmp/b2/newlangc',f,'u')
with ThreadPoolExecutor(4) as ex: R=list(ex.map(one,fs))
c=collections.Counter(a[0] for _,a,_,_ in R); print('base exits',c)
d=[f for f,a,b,_ in R if a!=b]; print('default diff',len(d)); 
for f in d[:20]:
    x=[r for r in R if r[0]==f][0]; print(f.replace('/tmp/p2432/',''),x[1][0],x[1][2][:120],x[2][0],x[2][2][:120])
os.makedirs('/tmp/q/cg',exist_ok=True); k=0
for f,a,b,u in R:
    if b[0]==0 and b[1]!=u[1] or b[0]!=u[0]:
        k+=1; open(f'/tmp/q/cg/{k}.0.c','wb').write(b[1]); open(f'/tmp/q/cg/{k}.u.c','wb').write(u[1]); open(f'/tmp/q/cg/{k}.name','w').write(f+f' {b[0]} {u[0]}')
print('switch changes C of',k)
