"""Every .nl of the tests with the prototype off and on."""
import subprocess,glob,os,sys,re,concurrent.futures as cf,collections,time
def run(f,m):
    t=time.perf_counter()
    try:p=subprocess.run(['/tmp/w/nl',f],capture_output=True,text=True,errors='replace',env=dict(os.environ,NLPROTO='3' if m=='1' else m,NLSTAT=''),timeout=60)
    except subprocess.TimeoutExpired:return 'to','',60,''
    e=re.sub(r'STAT.*\n','',p.stderr);return p.returncode,p.stdout+e,time.perf_counter()-t,(re.findall(r'\[([A-Z][A-Z0-9-]+)\]:',e) or ['ok'])[0]
def go(f):return f,run(f,'0'),run(f,'1')
F=sorted(glob.glob('/tmp/pr/**/*.nl',recursive=True))
with cf.ThreadPoolExecutor(4) as ex:R=list(ex.map(go,F))
print(len(F),'files, accepted',sum(a[0]==0 for _,a,_ in R),'->',sum(b[0]==0 for *_,b in R),'time',round(sum(a[2] for _,a,_ in R)),round(sum(b[2] for *_,b in R)))
for f,a,b in R:
    if a[:2]!=b[:2]:print(f,a[0],a[3],'->',b[0],b[3])
