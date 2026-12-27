import subprocess,sys,time
from multiprocessing import Pool
W='/home/user/w/wt_a/'
fs=subprocess.run(['git','ls-files','*.nl'],cwd=W,capture_output=True,text=True).stdout.split()
def r(b,*a):
    t=time.time()
    try: p=subprocess.run([b,*a],capture_output=True,timeout=100)
    except subprocess.TimeoutExpired: return (124,b'',b'',100)
    return p.returncode,p.stdout,p.stderr,time.time()-t
def g(f):
    o=[]; f=W+f
    a=r('base/newlangc','--check',f); b=r('b/newlangc','--errors=some','--check',f)
    if a[0]!=b[0] or a[1]!=b[1] or not b[2].startswith(a[2]) or (a[0]==0 and b[2]!=a[2]): o.append(('check',f,a[0],b[0]))
    c=r('base/newlangc',f); d=r('b/newlangc','--errors=some',f)
    import re
    h=lambda x: re.sub(rb'[0-9a-f]{32,64}',b'H',x)
    if c[0]!=d[0] or h(c[1])!=h(d[1]) or not d[2].startswith(c[2]): o.append(('emit',f,c[0],d[0]))
    return o,a[0],a[3],b[3],f,b[2].count(b': error(')
if __name__=='__main__':
    with Pool(4) as P: R=P.map(g,fs,8)
    bad=[x for q in R for x in q[0]]; print(len(fs),'files; differences',len(bad),bad[:5])
    F=[q for q in R if q[1]!=0]; print('refused',len(F),'time',sum(q[2] for q in F),sum(q[3] for q in F),'accepted time',sum(q[2] for q in R if q[1]==0),sum(q[3] for q in R if q[1]==0))
    for q in sorted(F,key=lambda q:-q[3])[:6]: print('%.2f -> %.2f'%(q[2],q[3]),q[5],q[4][len(W):])
