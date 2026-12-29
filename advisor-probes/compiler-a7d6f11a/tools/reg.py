import subprocess,sys,time,re,json,os,resource
from concurrent.futures import ThreadPoolExecutor
fs=[l.strip() for l in open(sys.argv[1])]; out=open(sys.argv[2],'w')
V={'old':'/tmp/w/n-ec0fd296/newlangc','new':'/tmp/w/n-a7d6f11a/newlangc'}
def one(a):
    f,v=a; t=time.time()
    try:
        p=subprocess.run([V[v],'--check',f],capture_output=True,text=True,errors='replace',timeout=60); rc=p.returncode; e=p.stderr
    except subprocess.TimeoutExpired: rc='TO'; e=''
    d=re.findall(r'(\d+:\d+)[^\n]*?error[^\[\n]*\[([A-Z0-9-]+)',e) or re.findall(r'\[([A-Z][A-Z0-9]*(?:-[A-Z0-9]+)+)\]',e)
    return dict(f=f,v=v,rc=rc,d=d[:1],t=round(time.time()-t,2),hint='check this bound' in e)
with ThreadPoolExecutor(int(sys.argv[3])) as ex:
    for r in ex.map(one,[(f,v) for f in fs for v in V]): out.write(json.dumps(r)+'\n')
