"""Random programs. An accepted program must never reach UB in the independent executor."""
import random, sys, collections, time
from multiprocessing import Pool
from mini import *; from run import *
STR='struct N { v: u32, a: link<N>, b: link<N> }\nstruct M { x: link<N>, y: link<M> }\n'
FL={'N':['a','b'],'M':['x','y']}; TG={'a':'N','b':'N','x':'N','y':'M'}
class G:
    def __init__(s,r): s.r=r; s.n=0; s.f=[]; s.ex=[]; s.mv=False
    def nm(s,p): s.n+=1; return f'{p}{s.n}'
    def pick(s,env,k,T,d): return [n for n,t in env.items() if t==(k,T,d)]
    def opt(s,env,T,d):
        if s.r.random()<.06: d=s.r.choice([n for n,t in env.items() if t=='dom'])
        c=[f'some({p})' for p in s.pick(env,'ptr',T,d)]*2+s.pick(env,'opt',T,d)*2
        for t in 'NM':
            for p in s.pick(env,'ptr',t,d): c+= [f'{p}.{f}' for f in FL[t] if TG[f]==T]
        if not c or s.r.random()<.15: return f'none<{T}>@{d}'
        return s.r.choice(c)
    def td(s,env): return s.r.choice('NNNM'),s.r.choice([n for n,t in env.items() if t=='dom'])
    def ptrs(s,env): return [(n,t) for n,t in env.items() if t[0]=='ptr']
    def cond(s,env):
        ps=s.ptrs(env)
        if ps and s.r.random()<.55:
            p,(k,T,d)=s.r.choice(ps); return f'same({s.opt(env,T,d)}, some({p}))'
        return f'input() < {s.r.randint(1,3)}'
    def init(s,env,g,T,d):
        fs=(['input()'] if T=='N' else [])+[s.opt(env,TG[f],d) for f in FL[T]]
        return f'init({g}, {d}, {", ".join(fs)})'
    def body(s,env,depth,n,loop=None,ret=None):
        env=dict(env); o=[]
        for _ in range(s.r.randint(1,n)):
            r=s.r.random(); ps=s.ptrs(env); T,d=s.td(env)
            if (not ps and r<.7) or r<.16:
                g=s.nm('g'); p=s.nm('p'); e=dict(env); i=s.init(env,g,T,d)
                if depth: e[p]=('ptr',T,d); o.append(f'alloc {T} as {g} {{ let {p} = {i}; {s.body(e,depth-1,n+1,loop,ret)} }} else {{ {s.tail(env,loop,ret)} }}')
            elif r<.36 and ps:
                p,(k,T,d)=s.r.choice(ps); f=s.r.choice(FL[T]); o.append(f'{p}.{f} = {s.opt(env,TG[f],d)};')
            elif r<.44 and ps:
                p,(k,T,d)=s.r.choice(ps)
                if T=='N': o.append(f'out {p}.v;')
            elif r<.62 and ps and depth:
                p,(k,T,d)=s.r.choice(ps); g=s.nm('g'); e=dict(env); ns=[]
                if T=='N': ns.append(s.nm('v'))
                for f in FL[T]: x=s.nm('o'); ns.append(x); e[x]=('opt',TG[f],d)
                if s.r.random()<.25: q=s.nm('p'); act=f'let {q} = {s.init(e,g,T,d)};'; e[q]=('ptr',T,d)
                else: act=f'free {g};'
                o.append(f'take {p} as ({", ".join(ns)}), {g} {{ {act} {s.body(e,depth-1,n,loop,ret)} }} else {{ {s.body(env,0,1,loop,ret)} }}')
            elif r<.76 and depth:
                p=s.nm('p'); x=s.opt(env,T,d)
                o.append(f'match {x} {{ none {{ {s.body(env,0,1,loop,ret)} }} some({p}) {{ {s.body({**env,p:("ptr",T,d)},depth-1,n,loop,ret)} }} }}')
            elif r<.84 and depth: o.append(f'if {s.cond(env)} {{ {s.body(env,depth-1,2,loop,ret)} }} else {{ {s.body(env,depth-1,2,loop,ret)} }}')
            elif r<.94 and depth:
                k=s.r.randint(0,2); ts=[s.td(env) for _ in range(k)]; ns=[s.nm('l') for _ in ts]
                e={**env,**{m:('opt',)+t for m,t in zip(ns,ts)}}; rs=[s.nm('o') for _ in ts]
                b=s.body(e,depth-1,n,ts,ret); fin='' if b.endswith('!;') else f'if input() < 2 {{ {s.exit("break",e,ts)} }} else {{ {s.exit("continue",e,ts)} }}'
                ini=', '.join(f'{m} = {s.opt(env,*t)}' for m,t in zip(ns,ts))
                if len(ts)==2 and s.r.random()<.4: ts[1]=ts[0]; x=s.opt(env,*ts[0]); ini=', '.join(f'{m} = {x}' for m in ns)
                o.append(f'let ({", ".join(rs)}) = loop ({ini}) {{ {b} {fin} }}'); env.update({m:('opt',)+t for m,t in zip(rs,ts)})
            elif s.f:
                f,ps_,rs,mv=s.r.choice(s.f); m={}; args=[]
                ds=[n for n,t in env.items() if t=='dom']
                for q,t in ps_:
                    if t=='dom': m[q]=s.r.choice(ds); args.append(m[q])
                    elif t[0]=='ptr':
                        c=s.pick(env,'ptr',t[1],m[t[2]])
                        if not c: break
                        args.append(s.r.choice(c))
                    else: args.append(s.opt(env,t[1],m[t[2]]))
                else:
                    x=[s.nm('o') for _ in rs]; o.append(f'let ({", ".join(([m["A"]] if mv else [])+x)}) = {f}({", ".join(args)});')
                    env.update({a:('opt',t[1],m[t[2]]) for a,t in zip(x,rs)})
        o.append(s.tail(env,loop,ret)); return ' '.join(o)
    def exit(s,k,env,ts):
        s.ex.append(ts); pre=['A'] if k=='return' and s.mv else []
        return k+' '+', '.join(pre+[s.opt(env,*t) for t in ts])+';'
    def tail(s,env,loop,ret):
        if s.r.random()<.8: return ''
        if loop is not None: return s.exit(s.r.choice(['break','continue']),env,loop)
        return s.exit('return',env,ret) if ret is not None else ''
    def prog(s):
        o=STR
        for i in range(s.r.choice([0,0,1,2])):
            s.mv=s.r.random()<.4
            ps=[('A','dom')]+([('B','dom')] if s.r.random()<.4 else [])
            for _ in range(s.r.randint(1,3)): ps.append((s.nm('q'),(s.r.choice(['ptr','ptr','opt']),s.r.choice('NNM'),s.r.choice(ps[:1+(len(ps)>1 and ps[1][1]=='dom')])[0])))
            rs=[('opt',s.r.choice('NNM'),'A') for _ in range(s.r.randint(0,1))]
            env=dict(ps); ty=lambda t:t if isinstance(t,str) and t!='dom' else 'domain' if t=='dom' else f'{t[0]}<{t[1]}>@{t[2]}'
            ret=[t[1:] for t in rs]
            b=s.body(env,2,2,None,ret)
            b+=' '+s.exit('return',env,ret)
            o+=f'fn f{i}({", ".join(n+": "+("set" if s.mv and n=="A" else ty(t)) for n,t in ps)}) -> ({", ".join((["own A"] if s.mv else [])+[*map(ty,rs)])}) {{ {b} }}\n'; s.f.append((f'f{i}',ps,rs,s.mv))
        s.mv=False; two=s.r.random()<.4; env={'D':'dom',**({'E':'dom'} if two else {})}
        return o+f'fn main() -> () {{ domain D; {"domain E;" if two else ""} {s.body(env,4,3,None,None)} finalize D; {"finalize E;" if two else ""} }}'
MUT=['kill','back','store','dom','alias','effect','take_self','carry_dis','keep','cap']
def repair(pr,types,bugs):
    """drop or neutralise failing statements until this checker accepts"""
    for n in range(80):
        ck=Checker(pr,bugs)
        try: return ck.check(),n
        except Reject as e:
            if not hasattr(e,'at'): return None,n
            b,k=e.at; x=b[k]
            if x[0] in ('break','continue','return') and 'unreachable' not in str(e):
                new=[('none',)+t for t in types[id(x)]]; new=x[1][:len(x[1])-len(new)]+new
                if x[1]==new: return None,n
                x[1][:]=new
            elif x[0]=='let' and x[2][0]=='init':          # keep it, so the grant stays consumed
                fs=pr[0]['N' if len(x[2][3])==3 else 'M']; new=[e if t is None else ('none',t,x[2][2]) for (_,t),e in zip(fs,x[2][3])]
                if new==x[2][3]: return None,n
                x[2][3][:]=new
            else: del b[k]
    return None,80
def work(a):
    seed,secs,bugs=a; r=random.Random(seed); c=collections.Counter(); ex=[]; t0=time.time(); keep=[]
    while time.time()-t0<secs:
        g=G(r); src=g.prog(); c['generated']+=1; p=P(lex(src))
        try: pr=p.program()
        except Syntax: c['syntax']+=1; continue
        assert len(p.exits)==len(g.ex)
        why,n=repair(pr,{id(x):t for x,t in zip(p.exits,g.ex)},bugs)
        if why is None: c['not repaired']+=1; continue
        ub=None; st=collections.Counter()
        for _ in range(10):
            R=Run(pr,[r.randint(0,3) for _ in range(40)],[r.randint(1,6)] if r.random()<.3 else [],limit=400)
            try: R.main(); c0='end'
            except Trap: c0='trap'
            except Limit: c0='limit'
            except UB as e: ub=str(e); break
            st[c0]+=1; st.update(R.stat)
        c['accepted']+=1; c['UB']+=ub is not None
        if ub: c['UB: '+ub]+=1; ex.append((len(repr(pr)),repr(pr),ub))
        c['with loop']+=why['loops']>0; c['node ended at run time']+=st['take']>0
        c['loop and node ended']+=st['take']>0 and why['loops']>0
        c['end refused at run time']+=st['refused']>0; c['leak trap']+=st['trap']>0
        c['with call']+=len(pr[1])>1; c['max passes']=max(c['max passes'],why['max_passes'])
        if not ub and why['loops']>1 and st['take']>2 and len(keep)<40: keep.append(repr(pr))
    return bugs,c,ex,keep
if __name__=='__main__':
    secs,base=float(sys.argv[1]),int(sys.argv[2]); import json
    jobs=[(base+i,secs,()) for i in range(4)]+[(base+100+i,secs/5,(m,)) for i,m in enumerate(MUT)]
    tot={}; allkeep=[]
    with Pool(4) as p:
        for b,c,ex,k in p.imap_unordered(work,jobs,chunksize=1):
            t=tot.setdefault(b,[collections.Counter(),[]]); mp=max(t[0]['max passes'],c['max passes']); t[0].update(c); t[0]['max passes']=mp; t[1]+=ex
            if not b: allkeep+=k
    print('CORRECT CHECKER'); 
    for k,v in sorted(tot[()][0].items()): print(f'{v:8} {k}')
    for e in sorted(tot[()][1])[:2]: print('UNSOUND',e)
    print('BROKEN CHECKERS (guided by themselves): accepted, UB found')
    for m in MUT: print(f'  {m:10}',tot[(m,)][0]['accepted'],tot[(m,)][0]['UB'])
    json.dump(allkeep,open('fuzz_keep.json','w'))
