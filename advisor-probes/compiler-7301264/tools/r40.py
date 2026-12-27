import subprocess,re,glob,os,sys,time
from concurrent.futures import ThreadPoolExecutor
os.makedirs('/tmp/w/r40',exist_ok=True)
def go(a):
    b,f=a; n='/tmp/w/r40/'+os.path.basename(f).split('.')[0]+'.nl'; 
    t=time.time()
    try:q=subprocess.run([b,'--check',n],capture_output=True,text=True,timeout=55)
    except subprocess.TimeoutExpired:return 'TIMEOUT'
    m=re.findall(r'^\S+?:(\d+):\d+\S*: error\([a-z]+\)\[([A-Z0-9-]+)\]',q.stderr,re.M)
    return 'OK' if q.returncode==0 else f'{m[0] if m else q.stderr[:150]} {time.time()-t:.1f}s'
G=sorted(glob.glob('/tmp/r/good/*.pank'));Bd=sorted(glob.glob('/tmp/r/bad/*.pank'))
for f in G+Bd: open('/tmp/w/r40/'+os.path.basename(f).split('.')[0]+'.nl','w').write(open(f).read())
B=['/tmp/b-'+x+'/newlangc' for x in sys.argv[1:]]
with ThreadPoolExecutor(4) as ex: R=list(ex.map(go,[(b,f) for b in B for f in G+Bd]))
n=len(G+Bd)
for i,b in enumerate(B): r=R[i*n:(i+1)*n]; print(b,'good',sum(x=='OK' for x in r[:len(G)]),len(G),'bad accepted',[os.path.basename(f) for f,x in zip(Bd,r[len(G):]) if x=='OK'])
for j,f in enumerate(G):
    r=[R[i*n+j] for i in range(len(B))]
    if any(x!='OK' for x in r): print(os.path.basename(f),r)
