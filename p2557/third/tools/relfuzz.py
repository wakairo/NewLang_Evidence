"""Random functions over 8-bit integers whose steps need relations between
values. A model runs every input (two values in full, a third at 48 points).
usage: relfuzz.py NEWLANGC SEED N [BASE]"""
import random,subprocess,sys,os,tempfile,numpy as np
from concurrent.futures import ProcessPoolExecutor
def program(seed):
    r=random.Random(seed); ty=r.choice(['i8','u8']); lo,hi=(-128,127) if ty=='i8' else (0,255)
    full=np.arange(lo,hi+1,dtype=np.int64)
    third=np.array(sorted(set([lo,lo+1,lo+2,hi,hi-1,hi-2,0,1,2,3,5,10,11,16,17]+[r.randint(lo,hi) for _ in range(34)])))
    third=third[(third>=lo)&(third<=hi)]
    a,b,c=np.meshgrid(full,full,third,indexing='ij'); V={'a':a.ravel(),'b':b.ravel(),'c':c.ravel()}
    live=np.ones(V['a'].size,bool); bad=False; out=[]; n=0
    def const():
        k=r.choice([0,1,2,3,5,7,10,11,12,15,16,20,60,100,127,hi]+([-1,-2,-5,-10,-11,-60,-100,-128] if lo else []))
        return k if lo<=k<=hi else 1
    def atom():
        if r.random()<.35: k=const(); return f'{ty}({k})',np.int64(k)
        v=r.choice(list(V)); return v,V[v]
    def cond():
        v=r.choice(list(V)); y,yv=atom(); op=r.choice(['<','<=','>','>=','<','>','==','!='])
        f={'<':np.less,'<=':np.less_equal,'>':np.greater,'>=':np.greater_equal,'==':np.equal,'!=':np.not_equal}[op]
        return f'{v} {op} {y}',np.broadcast_to(f(V[v],yv),live.shape)
    def test():
        k=r.choice([1,1,2,2,3]); j=r.choice(['&&','||','||','||']); cs=[cond() for _ in range(k)]
        m=cs[0][1]
        for x in cs[1:]: m=(m&x[1]) if j=='&&' else (m|x[1])
        return f' {j} '.join(x[0] for x in cs),m
    for _ in range(r.randint(1,3)):
        s,m=test()
        if not (live&~m).any() and r.random()<.9: continue
        out.append(f'    if ({s}) {{ return {ty}(0); }} else {{ unit }};'); live=live&~m
    for _ in range(r.randint(3,9)):
        t=f't{n}'; n+=1; k=r.random()
        if k<.72:
            op=r.choice(['+','-','-','*','*']+['/','%']); x=r.choice(list(V)); xv=V[x]; y,yv=atom()
            if op in '/%':
                d=np.where(yv==0,1,yv); q=np.sign(xv)*np.sign(d)*(np.abs(xv)//np.abs(d)); z=q if op=='/' else xv-q*d
            else: z=xv+yv if op=='+' else xv-yv if op=='-' else xv*yv
            z=np.broadcast_to(z,live.shape); over=bool((live&((z<lo)|(z>hi))).any()) or (op in '/%' and bool((live&(yv==0)).any()))
            # mostly keep to steps that the model calls correct
            if over and r.random()<.93: n-=1; continue
            bad=bad or over
            out.append(f'    let {t} = {x} {op} {y};'); V[t]=z
        elif k<.9:
            s,m=test(); x,xv=atom(); y,yv=atom(); out.append(f'    let {t} = if ({s}) {{ {x} }} else {{ {y} }};')
            V[t]=np.broadcast_to(np.where(m,xv,yv),live.shape)
        else:
            s,m=test(); n-=1
            if not (live&~m).any() and r.random()<.9: continue
            out.append(f'    if ({s}) {{ return {ty}(0); }} else {{ unit }};'); live=live&~m
    last=f't{n-1}' if n else 'a'
    return f'fn f(a: {ty}, b: {ty}, c: {ty}) -> {ty} {{\n'+'\n'.join(out)+f'\n    {last}\n}}\nfn main() -> unit {{ unit }}\n',bad,bool(live.any())
def one(x):
    seed,bins=x; src,bad,live=program(seed)
    with tempfile.NamedTemporaryFile('w',suffix='.nl') as f:
        f.write(src); f.flush(); r=[]
        for i,b in enumerate(bins):
            p=subprocess.run([b,'--check',f.name],capture_output=True,text=True,timeout=120)
            if not i and not p.returncode:
                q=subprocess.run([b,f.name],capture_output=True,text=True,timeout=120)
                if q.returncode: print('NO C',seed,(q.stderr+q.stdout[:0])[:150],flush=True)
            r.append((p.returncode,(p.stderr+p.stdout)[:200].split('nl:')[-1]))
    return seed,src,bad,live,r
if __name__=='__main__':
    bins=[sys.argv[1]]+sys.argv[4:5]; s,n=int(sys.argv[2]),int(sys.argv[3])
    good=wrong=0; acc=[0]*len(bins); lost=[]; dead=0; ref={}
    with ProcessPoolExecutor(4) as x:
        for seed,src,bad,live,r in x.map(one,[(i,bins) for i in range(s,s+n)],chunksize=8):
            dead+=not live
            if any(k[0] not in(0,1,3,4) for k in r): print('CRASH',seed,r)
            if bad:
                wrong+=1
                if r[0][0]==0: print('WRONG ACCEPTED',seed,[k[0] for k in r]); print(src)
            else:
                good+=1
                for i,k in enumerate(r): acc[i]+=k[0]==0
                if len(r)>1 and r[0][0] and not r[1][0]: lost.append((seed,live,r[0][1]))
                if r[0][0] and live: ref.setdefault(r[0][1].split('[')[-1].split(']')[0],[]).append(seed)
    print('good',good,'accepted',acc,'wrong',wrong,'dead',dead,'lost',lost[:10],len(lost)); print({k:(len(v),v[:6]) for k,v in ref.items()})
