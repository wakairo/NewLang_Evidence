"""How many right programs are lost, and how long does a refusal take, when the trials are capped? usage: caps.py MODE CAP.."""
import sys,random,concurrent.futures as cf,os,subprocess,re,collections,threading,time
src=open('/tmp/w/flatfuzz.py').read().split("def go(i)")[0].replace("BIN,SEED,N=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])","SEED=1")
ff={};exec(src,ff)
sys.path.insert(0,'/tmp/w')
import table,hap2,flat_ as FL
MODE=sys.argv[1];CAPS=[int(x) for x in sys.argv[2:]]
def check(t,m,cap=None):
    f=f'/tmp/w/cp_{threading.get_ident()}.nl';open(f,'w').write(t);e=dict(os.environ,NLPROTO=m)
    if cap:e['NLTRIALS']=str(cap)
    t0=time.perf_counter()
    try:p=subprocess.run(['/tmp/w/nl','--check',f],capture_output=True,text=True,env=e,timeout=90);rc=p.returncode
    except subprocess.TimeoutExpired:rc=-9
    dt=time.perf_counter()-t0;os.remove(f);return rc,dt
P=[]
for seed in(1,2,3):
    for i in range(1000):
        txt,fns,steps,calls=ff['gen'](random.Random(seed*1000003+i));ok=True
        try:
            for s in steps:
                for k in(True,False):
                    for m in(True,False):ff['step'](s,k,m,1,fns)
            for g in fns.values():
                for k in(True,False):ff['fn'](g,k,1,2,None,[],fns)
        except ff['Bad']:ok=False
        P.append(('random',ok,txt))
for name,v in table.T.items():
    for n in(1,2,4,8):P.append(('hand '+name.split('/')[0],v[0]=='ok',table.text(name,n)))
for name,g in FL.S.items():
    for n in(1,2,4,8):P.append(('hand 同じ関数で続ける',name.startswith('GOOD'),FL.H+FL.C+"fn main() -> unit { "+g(n)+" unit }\n"))
with cf.ThreadPoolExecutor(3) as ex:
    base=list(ex.map(lambda p:check(p[2],'0'),P))
    print('programs',len(P),'right',sum(p[1] for p in P),'accepted without',sum(b[0]==0 for b in base),'time',round(sum(b[1] for b in base),1),'max',round(max(b[1] for b in base),2),flush=True)
    for cap in CAPS:
        R=list(ex.map(lambda p:check(p[2],MODE,cap),P))
        new=collections.Counter(p[0].split()[0] for p,b,r in zip(P,base,R) if r[0]==0 and b[0]!=0 and p[1])
        bad=[p for p,r in zip(P,R) if r[0]==0 and not p[1]];lost=sum(b[0]==0 and r[0]!=0 for b,r in zip(base,R))
        print([(i,p[0],p[1],b[0]) for i,(p,b,r) in enumerate(zip(P,base,R)) if r[0]==-9]);[open(f'to{i}.nl','w').write(p[2]) for i,(p,r) in enumerate(zip(P,R)) if r[0]==-9]
        ref=sorted((r[1] for r in R if r[0]!=0),reverse=True)
        acc=sorted((r[1] for r in R if r[0]==0),reverse=True)
        print('cap',cap,'newly accepted',dict(new),'lost',lost,'wrong',len(bad),'slowest refusals',[round(x,1) for x in ref[:4]],'slowest accepted',[round(x,1) for x in acc[:3]],'total',round(sum(r[1] for r in R)),flush=True)
