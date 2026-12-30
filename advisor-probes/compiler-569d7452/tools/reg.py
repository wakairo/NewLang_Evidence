import subprocess,sys,time,re,json
from concurrent.futures import ThreadPoolExecutor
ix=[l.rstrip('\n').split('\t') for l in open('/tmp/w/in.idx')]
def one(a):
    h,v=a;t=time.time()
    try:
        p=subprocess.run([f'/tmp/b-{v}/newlangc','--check',f'/tmp/w/in/{h}.nl'],capture_output=True,text=True,errors='replace',timeout=30); rc=p.returncode;e=p.stderr
    except subprocess.TimeoutExpired: rc='TO';e=''
    return dict(h=h,v=v,rc=rc,d=re.findall(r'\[([A-Z][A-Z0-9]*(?:-[A-Z0-9]+)+)\]',e)[:1],t=round(time.time()-t,2),e=e[:1500])
with ThreadPoolExecutor(3) as ex, open('/tmp/w/reg.jsonl','w') as o:
    for r in ex.map(one,[(h,v) for h,n in ix for v in ('old','new')]): o.write(json.dumps(r)+'\n')
