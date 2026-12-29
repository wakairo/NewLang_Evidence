import subprocess,sys,time,re,json
from concurrent.futures import ThreadPoolExecutor
ix=[l.rstrip('\n').split('\t') for l in open('/home/user/w/in.idx')]
B='/home/user/b-%s/newlangc'
def one(a):
    h,v=a;f=f'/home/user/w/in/{h}.nl';t=time.time()
    try:
        p=subprocess.run([B%v,'--check',f],capture_output=True,text=True,errors='replace',timeout=30); rc=p.returncode; e=p.stderr
    except subprocess.TimeoutExpired: rc='TO'; e=''
    d=re.findall(r'\[([A-Z][A-Z0-9]*(?:-[A-Z0-9]+)+)\]',e)
    return dict(h=h,v=v,rc=rc,d=d[:1],t=round(time.time()-t,2),old='check this bound' in e,new='left operand is bounded' in e,e=e[:1500])
with ThreadPoolExecutor(3) as ex, open('/home/user/w/reg.jsonl','w') as o:
    for r in ex.map(one,[(h,v) for h,n in ix for v in ('old','new')]): o.write(json.dumps(r)+'\n')
