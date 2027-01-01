"""carry.py SEED N CAND : loops whose parameters are owners that a continue keeps, changes, swaps, ends or replaces.
Every right program has to pass with the ptr owner, in --check and as C, and has to give the numbers of the same text with `num`, which owns nothing.
Every wrong one (an owner left or used twice, a pointer from before the change) has to be refused. MORE=1: a loop in a function, on a formal, two loops in turn, an inner loop."""
import sys,random,collections,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import exits as X, nest as N
from concurrent.futures import ThreadPoolExecutor
NUM='struct Page { no: u8 }\nstruct Keep { no: u8 }\nsum Slot { Empty, Full(Keep), }\nfn open(v: u8) -> Slot {\n match try_allocate_one<Page>() { None => { Slot::Empty }, Some(g) => { let OneBacking { allocation: mem, raw: w } = g; deallocate(mem, w); Slot::Full(Keep { no: v }) }, }\n}\nfn end(k: Keep) -> u8 { k@no }\n'
class G:
    def __init__(s,r,kind,wrong): s.r=r; s.kind=kind; s.n=0; s.wrong=wrong; s.sites=0
    def new(s,p): s.n+=1; return f'{p}{s.n}x'
    def bad(s):
        s.sites+=1; return s.wrong and s.wrong[0]==s.sites and s.wrong[1]
    def op(s,x,y): # statements that turn the Keep x into the Keep y
        o=s.r.choice(['chg','slot','dom','part']); v=s.r.randrange(1,60); s.sites+=0
        if s.kind=='num': return f'let Keep {{ no }} = {x}; let {y} = Keep {{ no: {"no" if o=="part" else f"u8({v})"} }}; '
        return f'let {y} = {{ {N.ops("ptr",o,x,v)} }}; '
    def finish(s,env,t): # end all the owners in env; the last number goes to t
        out=''
        for x,k in list(env.items()):
            b=s.bad()
            if b=='leak': continue
            q=s.new('q'); out+=f'let {q} = {"end" if k=="K" else "close"}({x}); '; t=q
            if b=='twice': out+=f'let {q}z = {"end" if k=="K" else "close"}({x}); '
        return out,t
    def slot(s,env): # an expression of type Slot out of env
        c=[x for x in env]+['none','open']; x=s.r.choice(c)
        if x=='none': return 'Slot::Empty'
        if x=='open': return f'open(u8({s.r.randrange(5,99)}))'
        k=env.pop(x); return x if k=='S' else f'Slot::Full({x})'
    def leaf(s,env,go):
        env=dict(env); t='t'; r=s.r
        if go and r.random()<.7:
            args=[]
            for p in s.params:
                if p=='S': args.append(s.slot(env)); continue
                ks=[x for x,k in env.items() if k=='K']
                if not ks: break
                x=r.choice(ks); del env[x]; args.append(x)
            else:
                pre,t=s.finish(env,t); return f'{pre}continue({", ".join(args+["i + u8(1)",t])});'
            env=dict(s.env0)
        ks=[x for x,k in env.items() if k=='K']
        if s.ret=='K':
            if not ks: return None
            e=r.choice(ks); del env[e]
        elif s.ret=='S': e=s.slot(env)
        else: e=None
        pre,t=s.finish(env,t); return f'{pre}{s.out} {e or t};'
    def tree(s,env,d,go):
        r=s.r
        if d==0 or r.random()<.1:
            s.env0=env; return s.leaf(env,go)
        k=r.randrange(7); ss=[x for x,v in env.items() if v=='S']; ks=[x for x,v in env.items() if v=='K']
        sub=lambda e:s.tree(e,d-1,go)
        if k==0: a,b=sub(env),sub(env); return a and b and f'if ({r.choice("cd")}) {{ {a} }} else {{ {b} }}'
        if k==1: a,b=sub(env),sub(env); return a and b and f'match side({r.choice("cd")}) {{ Left => {{ {a} }}, Right => {{ {b} }}, }}'
        if k==2 and ss:
            x=r.choice(ss); e=dict(env); del e[x]; y=s.new('m'); a=sub(e); b=sub({**e,y:'K'}); return a and b and f'match {x} {{ Empty => {{ {a} }}, Full({y}) => {{ {b} }}, }}'
        if k==3: y=s.new('o'); a=sub({**env,y:'S'}); return a and f'let {y} = open(u8({r.randrange(5,99)})); {a}'
        if k==4 and ks:
            x=r.choice(ks); e=dict(env); del e[x]; y=s.new('k'); o=s.op(x,y); b=s.bad()
            if b=='stale' and s.kind!='num': o=f'let Keep {{ at: at0, mem: m0, life: l0 }} = {x}; let {x}z = Keep {{ at: at0, mem: m0, life: l0 }}; '+f'let {y} = {{ {N.ops("ptr","slot",x+"z",3)} }}; '; o+=f'let Keep {{ at: a8, mem: m8, life: l8 }} = {y}; let v8 = loan_read(l8) {{ |s| let w8 = ref_from_ptr(read, at0, s); read(w8@no) }}; let {y} = Keep {{ at: a8, mem: m8, life: l8 }}; '.replace(f'let {y} =',f'let {y}w ='); o+=''; a=sub({**e,y+'w':'K'}); return a and o+a
            a=sub({**e,y:'K'}); return a and o+a
        if k==5 and env:
            x=r.choice(list(env)); e=dict(env); kd=e.pop(x); a=sub(e); q=s.new('q'); return a and f'let {q} = {"end" if kd=="K" else "close"}({x}); {a}'
        if k==6 and ks and len(env)>1:
            x=r.choice(ks); z=r.choice([y for y in env if y!=x]); e=dict(env); del e[x]; kz=e.pop(z); y=s.new('s')
            a=sub({**e,y:'S'}); c=r.choice('cd'); f=lambda w,k:w if k=='S' else f'Slot::Full({w})'; en=lambda w,k:f'let {w}e = {"end" if k=="K" else "close"}({w}); '
            return a and f'let {y} = if ({c}) {{ {en(z,kz)}{f(x,"K")} }} else {{ {en(x,"K")}{f(z,kz)} }}; {a}'
        return s.tree(env,d-1,go)
    def loop(s,given,out='break',ret=None):
        r=s.r; s.out=out; s.ret=ret or r.choice('KSU'); s.params=''.join(r.choice('KS') if v=='K' else 'S' for v in given.values()); ps=dict(zip([s.new('p') for _ in s.params],s.params))
        ini=', '.join(f'{p} = '+(x if k==v else f'Slot::Full({x})') for (p,k),(x,v) in zip(ps.items(),given.items()))
        if r.random()<.35 and len(ps)<3: p=s.new('p'); ps[p]='S'; s.params+='S'; ini+=f', {p} = '+r.choice(['Slot::Empty','open(u8(4))'])
        last=s.tree(ps,1,False); body=s.tree(ps,r.choice([1,2,3,4]),True)
        return last and body and f'loop ({ini}, i = u8(0), t = u8(0)) {{ if (i >= u8(3)) {{ {last} }} else {{ unit }}; {body} }}',s.ret
    def use(s,e,k): return e if k=='U' else f'let r = {e}; '+('end(r)' if k=='K' else 'close(r)')
def make(seed,kind,wrong=None):
    r=random.Random(seed); g=G(r,kind,wrong); two=r.random()<.55; dom=X.TWO if two else X.ONE; given={'a':'K','b':'K'} if two else {'a':'K'}; more=os.environ.get('MORE'); how=r.randrange(4) if more else 0
    if r.random()<.25 and not two: dom='let a = open(u8(2)); %s'; given={'a':'S'}
    if how in(1,2):
        sig=', '.join(f'{x}: {"Keep" if v=="K" else "Slot"}' for x,v in given.items()); l,k=g.loop(given,'return' if how==2 else 'break')
        if not l: return None,0
        t=f'fn f({sig}, c: bool, d: bool) -> {dict(K="Keep",S="Slot",U="u8")[k]} {{ {l} }}\n',dom%g.use(f'f({", ".join(given)}, c, d)',k)
    else:
        l,k=g.loop(given)
        if not l: return None,0
        if how==3 and k!='U':
            l2,k2=g.loop({'z':k}); 
            if not l2: return None,0
            t='',dom%(f'let z = {l}; '+g.use(l2,k2))
        else: t='',dom%g.use(l,k)
    return ((NUM if kind=='num' else X.W.PTR)+X.COMMON+t[0]+f'export(c) fn go(c: bool, d: bool) -> u8 {{ {t[1]} }}\nfn main() -> unit {{ unit }}\n'),g.sites
if __name__=='__main__':
    s,n,K=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]; native=os.environ.get('RUN'); J=[]
    for i in range(s,s+n):
        t,sites=make(i,'num')
        if not t: continue
        J.append((i,'num',t)); J.append((i,'ptr',make(i,'ptr')[0]))
        rr=random.Random(i*7)
        if sites and rr.random()<.7: w=(rr.randrange(1,sites+1),rr.choice(['leak','twice','stale'])); tt=make(i,'ptr',w)[0]; J+=[(i,'bad '+w[1],tt)] if tt and tt!=J[-1][2] else []
    def one(j):
        try: return X.run(K,j[2],native)
        except Exception as e: return (9,9,type(e).__name__,'')
    with ThreadPoolExecutor(4) as pool: R=list(pool.map(one,J))
    c=collections.Counter(); ref=collections.Counter(); bad=[]; num={}
    for j,a in zip(J,R):
        v='yes' if a[:2]==(0,0) else 'CHECKONLY' if a[0]==0 else 'no'; 
        if j[1]=='num': num[j[0]]=(v,a)
        if j[1]=='ptr':
            c[f'num {num[j[0]][0]} ptr {v}']+=1
            if v!='yes': ref[a[2]]+=1; bad.append((j[0],v,a[2],num[j[0]][0]))
            elif native and num[j[0]][0]=='yes' and a[3]!=num[j[0]][1][3]: bad.append((j[0],'RUN',num[j[0]][1][3][:150],a[3][:200]))
        elif j[1]!='num':
            c[f'{j[1]} {v}']+=1
            if v!='no': bad.append((j[0],'WRONG ACCEPTED',j[1],v))
            else: ref['wrong: '+a[2]]+=1
    print(dict(c)); print(dict(ref))
    for b in sorted(bad,key=lambda b:(b[1]=='no',b[0]))[:int(os.environ.get('SHOW','14'))]: print(b)
