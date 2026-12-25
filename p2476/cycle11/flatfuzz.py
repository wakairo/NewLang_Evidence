"""Random functions that choose between allocations, against an evaluator that runs every combination of the flags.
usage: ownfuzz.py COMPILER SEED N"""
import random,subprocess,sys,re,os,collections,itertools,concurrent.futures as cf
BIN,SEED,N=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
H="struct Node { payload: u8, }\n"
class Bad(Exception):pass
class Ret(Exception):
    def __init__(s,v):s.v=v
# tree: statements ('rel',x) ('if',flag,A,B) ('ret',x) ('vif',new,flag,A,x,B,y) ('move',new,x) ('call',new,f,flag,x,y) ('step',k) ('sif' unit)
def text(b,ret=None):
    o=[]
    for s in b:
        k=s[0]
        if k=='rel':o.append(f"{{ let OneBacking {{ allocation, raw }} = {s[1]}; deallocate(allocation, raw); unit }};")
        elif k=='ret':o.append(f"return {s[1]};")
        elif k=='move':o.append(f"let {s[1]} = {s[2]};")
        elif k=='if':o.append(f"if ({s[1]}) {{ {text(s[2])} {'' if ends(s[2]) else 'unit'} }} else {{ {text(s[3])} {'' if ends(s[3]) else 'unit'} }};")
        elif k=='vif':o.append(f"let {s[1]} = if ({s[2]}) {{ {text(s[3])} {s[4]} }} else {{ {text(s[5])} {s[6]} }};")
        elif k=='call':o.append(f"let {s[1]} = {s[2]}({s[3]}, {s[4]}, {s[5]});")
    return ' '.join(o)
def ends(b):return bool(b) and b[-1][0]=='ret'
def exe(b,env,flags,tr,fns):
    def take(x):
        v=env.get(x)
        if v is None:raise Bad(x)
        env[x]=None;return v
    for s in b:
        k=s[0]
        if k=='rel':tr.append(take(s[1]))
        elif k=='ret':raise Ret(take(s[1]))
        elif k=='move':env[s[1]]=take(s[2])
        elif k=='if':exe(s[2] if flags[s[1]] else s[3],env,flags,tr,fns)
        elif k=='vif':
            t=flags[s[2]];exe(s[3] if t else s[5],env,flags,tr,fns);env[s[1]]=take(s[4] if t else s[6])
        elif k=='call':
            a,c=take(s[4]),take(s[5]);env[s[1]]=fn(fns[s[2]],flags[s[3]],a,c,flags,tr,fns)
def fn(f,flag,a,c,flags,tr,fns):
    e={'first':a,'second':c};fl={'k':flag}
    try:exe(f[0],e,fl,tr,fns);v=e.get(f[1])
    except Ret as r:v=r.v;left=True
    else:
        if v is None:raise Bad('tail')
        e[f[1]]=None
    if any(x is not None for x in e.values()):raise Bad('leak')
    return v
def gen(r):
    fresh=itertools.count()
    def nm():return f'v{next(fresh)}'
    err=.12
    def arm(live,flag,mode,depth):  # returns block, survivor
        live=list(live);b=[];keep=r.choice(live)
        if depth and r.random()<.3 and len(live)>1:
            n=nm();b2,x=arm(live,flag,'v',0);b3,y=arm(live,flag,'v',0);b.append(('vif',n,flag,b2,x,b3,y));live=[n];keep=n
        for x in live:
            if x!=keep and r.random()>err:b.append(('rel',x))
        if r.random()<err/2:b.append(('rel',r.choice(live)))
        if r.random()<.2:n=nm();b.append(('move',n,keep));keep=n
        if mode=='r':b.append(('ret',keep));return b,None
        return b,keep
    fns={};txt=''
    for i in range(r.choice([0,1,1,2])):
        k=r.randrange(5);L=['first','second'];name=f'g{i}'
        if k==0:f=([('if','k',arm(L,'k','r',1)[0],arm(L,'k','r',1)[0])],None)
        elif k==1:f=([('if','k',arm(L,'k','r',1)[0],[])],0)
        elif k==2:a,x=arm(L,'k','v',1);b,y=arm(L,'k','v',1);f=([('vif','z','k',a,x,b,y)],'z')
        elif k==3 and fns:f=([('call','z',r.choice(list(fns)),'k','first','second')],'z')
        else:a,x=arm(L,'k','v',1);f=(a,x)
        if f[1]==0:b,x=arm(L,'k','v',0);f=(f[0]+b,x)
        fns[name]=f;body=text(f[0]);txt+=f"fn {name}(k: bool, first: OneBacking, second: OneBacking) -> OneBacking {{ {body} {f[1] or ''} }}\n"
    steps=[]
    TYPE=0
    for j in range(1):
        n=r.choice([2,3,4]);names=list('abcd'[:n]);live=list(names);b=[]
        flags=['k','m'] if r.random()<.5 else ['k']
        for _ in range(r.choice([1,2,2,3,4])):
            if len(live)<2:break
            z=nm();x,y=r.sample(live,2);fl=r.choice(flags)
            if fns and r.random()<.5:b.append(('call',z,r.choice(list(fns)),fl,x,y))
            else:
                A,p=arm([x,y],fl,'v',0);B,q=arm([x,y],fl,'v',0);b.append(('vif',z,fl,A,p,B,q))
            live=[v for v in live if v not in(x,y)]+[z]
            if r.random()<.5:v=r.choice(live);live.remove(v);b.append(('rel',v))
        r.shuffle(live)
        for v in live:
            if r.random()>err/2:b.append(('rel',v))
        if r.random()<err:b.append(('rel',r.choice(names)))
        steps.append((b,n))
    calls=[(0,r.random()<.5,r.random()<.5) for _ in range(r.choice([1,2]))]
    R=lambda v:f"{{ let OneBacking {{ allocation, raw }} = {v}; deallocate(allocation, raw); unit }};"
    for j,(b,n) in enumerate(steps):
        body=text(b,None)+' unit'
        for i in range(n-1,-1,-1):
            body=f"match try_allocate_one<Node>() {{ None => {{ {' '.join(R(v) for v in 'abcd'[:i])} unit }}, Some({'abcd'[i]}) => {{ {body} }}, }}"
        txt+=f"fn s{j}(k: bool, m: bool) -> unit {{ {body} }}\n"
    txt=H+txt+"fn main() -> unit { "+' '.join(f"s{j}({str(k).lower()}, {str(m).lower()});" for j,k,m in calls)+" unit }\n"
    return txt,fns,steps,calls
def step(s,k,m,base,fns):
    b,n=s;tr=[];e={v:base+i for i,v in enumerate('abcd'[:n])};exe(b,e,{'k':k,'m':m},tr,fns)
    if any(v is not None for v in e.values()):raise Bad('leak')
    return tr
def go(i):
    txt,fns,steps,calls=gen(random.Random(SEED*1000003+i))
    ok=True
    try:
        for b in steps:
            for k in(True,False):
                for m in(True,False):step(b,k,m,1,fns)
        for f in fns.values():
            for k in(True,False):fn(f,k,1,2,None,[],fns)
    except Bad:ok=False
    p=f'/tmp/w/ff{SEED}_{i}';open(p+'.nl','w').write(txt)
    q=subprocess.run([BIN,p+'.nl'],capture_output=True,text=True);code=(re.findall(r'\[([A-Z][A-Z0-9-]+)\]:',q.stderr) or ['-'])[0];nat=None
    if q.returncode==0 and ok:
        want=[];n=1
        for j,k,m in calls:want+=[f'A{n+t}' for t in range(steps[j][1])]+[f'F{x}' for x in step(steps[j],k,m,n,fns)];n+=steps[j][1]
        open(p+'.c','w').write(q.stdout)
        c=subprocess.run(['gcc-14','-std=c17','-w','-O0','-fno-builtin',p+'.c','/tmp/w/tr.o','-Wl,--wrap=malloc,--wrap=free','-o',p],capture_output=True,text=True)
        nat='cc' if c.returncode else 'same' if (lambda g:g.returncode==0 and g.stdout.split()==want)(subprocess.run([p],capture_output=True,text=True)) else 'DIFF'
        for x in('.c',''):os.path.exists(p+x) and os.remove(p+x)
    os.remove(p+'.nl');return (ok,q.returncode,code,nat),txt
subprocess.run(['gcc-14','-c','-fno-builtin','/home/user/p2476/tests/p2429/trace.c','-o','/tmp/w/tr.o'],check=True)
with cf.ThreadPoolExecutor(4) as ex:R=list(ex.map(go,range(N)))
C=collections.Counter(k for k,_ in R)
for k,n in sorted(C.items(),key=lambda t:-t[1]):print(n,'valid' if k[0] else 'broken',*k[1:])
seen=set()
for k,t in R:
    if (not k[0] and k[1] in(0,4)) or k[3] in('DIFF','cc') or 'INTERNAL' in k[2] or (k[0] and k[1]):
        if k not in seen:seen.add(k);print(k);print(t)
