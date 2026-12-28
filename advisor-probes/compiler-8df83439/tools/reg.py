import subprocess,sys,os,re,time,resource,json
from concurrent.futures import ThreadPoolExecutor
# usage: reg.py out.jsonl listfile ver...
out,lst,*V=sys.argv[1:]
MEM=int(os.environ.get('MEMG','3500'))<<20; TO=int(os.environ.get('TO','60')); J=int(os.environ.get('J','4'))
def one(a):
    f,v=a; t=time.time(); e=f'/tmp/err/{os.path.basename(f)}.{v}'
    with open(e,'wb') as fe:
        p=subprocess.Popen(['prlimit',f'--as={MEM}','timeout',str(TO),f'/tmp/b_{v}/newlangc','--check',f],stdout=subprocess.DEVNULL,stderr=fe)
        _,st,ru=os.wait4(p.pid,0); p.returncode=0
    s=open(e,errors='replace').read(); os.remove(e)
    d=re.findall(r'^[^\n]*?:(\d+):\d+: error[^\[\n]*\[([A-Z0-9-]+)\]',s,re.M) or re.findall(r'()error[^\[\n]*\[([A-Z0-9-]+)\]',s)
    return dict(f=f,v=v,rc=os.waitstatus_to_exitcode(st),d=d[:1],t=round(time.time()-t,2),mb=ru.ru_maxrss>>10,e='' if d or not s else s[:200])
os.makedirs('/tmp/err',exist_ok=True)
L=[l.strip() for l in open(lst) if l.strip()]
with ThreadPoolExecutor(J) as ex, open(out,'w') as o:
    for r in ex.map(one,[(f,v) for f in L for v in V]): o.write(json.dumps(r)+'\n')
