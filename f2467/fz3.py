import random,itertools,sys,time,collections
from lib import *
NP=3
LOOP=os.environ.get('LOOP')=='1'
NOISE=os.environ.get('NOISE')=='1'
PRE=N+"struct Lease { p: ptr<Node>, o: Allocation }\nstruct Full { life: LifetimeDomain, p: ptr<Node>, o: Allocation }\n"+OWN+CH+"""fn relay(l: Lease) -> Lease { l }
fn relayf(l: Full) -> Full { let Full { life, p, o } = l; Full { life: life, p: p, o: o } }
fn pass(l: LifetimeDomain) -> LifetimeDomain { l }
fn scratch(l: LifetimeDomain) -> LifetimeDomain { let g = match try_allocate_one<u16>() { None => { return l; }, Some(g) => { g }, }; let OneBacking { allocation, raw } = g; deallocate(allocation, raw); l }
fn drop(l: LifetimeDomain, p: ptr<Node>, o: Allocation) -> LifetimeDomain { let em = loan_exclusive_read(l) { |e| destroy(p, e) }; deallocate(o, erase_slot<Node>(em)); l }
fn opt(on: bool) -> Option<u8> { if (on) { Option<u8>::Some(u8(1)) } else { Option<u8>::None } }
fn nop() -> unit { return unit; }
fn ten() -> unit { nop(); nop(); nop(); nop(); nop(); nop(); nop(); nop(); nop(); nop() }
fn odd(o: Option<u8>) -> unit { match o { None => { return unit; }, Some(q) => { nop() }, }; nop() }
"""
SOME=lambda y:f"Option<ptr<Node>>::Some({y})"
class Bad(Exception): pass
class G:
    def __init__(s,seed):
        s.r=random.Random(seed); s.k=0; s.fns=[]; s.code=[]; s.steps=[]; s.life='life'; s.names=list('abc'[:s.r.choice((2,3,3))]); s.pv=list(s.names); s.own={n:(n,f'{n}_o') for n in s.names}; s.reads=[]
    def f(s,p='v'): s.k+=1; return f'{p}{s.k}'
    # link op returns (text using s, simfn)
    def lop(s,depth=0):
        r=s.r; x,y=r.choice(s.pv),r.choice(s.pv); t=r.randrange(6)
        if depth<2 and r.random()<.45:
            i=r.randrange(NP); A,ga=s.seq(1,2,depth+1); B,gb=s.seq(0,1,depth+1); m=r.randrange(5); g=lambda S:(ga if S.b[i] else gb)(S)
            if m<=1: return f"if (pick{i}) {{ {A} }} else {{ {B} }}",g
            if m==2:
                q=s.f('o'); return f"match opt(pick{i}) {{ None => {{ {B} }}, Some({q}) => {{ {A} }}, }}",g
            fn=s.f('f'); T,gt=s.seq(0,2,depth+1); ps=', '.join([f"pick{j}: bool" for j in range(NP)]+[f"{p}: ptr<Node>" for p in s.pv])
            args=', '.join([f"pick{j}" for j in range(NP)]+s.pv)
            if m==3: bd=f"if (pick{i}) {{ {A[:-5]} return unit; }} else {{ {B} }}; {T}"
            else: bd=f"match opt(pick{i}) {{ None => {{ {B} }}, Some(zz) => {{ {A[:-5]} return unit; }}, }}; {T}"
            s.fns.append(f"fn {fn}({ps}, s: ref<read,LifetimeDomain>) -> unit {{ {bd} }}\n")
            def h(S):
                if S.b[i]: ga(S)
                else: gb(S); gt(S)
            return f"{fn}({args}, s)",h
        if t<=1: return f"link({x}, {SOME(y)}, s)",lambda S:S.w(S.v[x],S.v[y])
        if t==2: return f"link({x}, {NONE}, s)",lambda S:S.w(S.v[x],None)
        if t==3: return f"link({x}, next({y}, s), s)",lambda S:S.w(S.v[x],S.n(S.v[y]))
        q=s.f('t')
        if t==4:
            def g(S):
                m=S.n(S.v[x])
                if m is not None: S.w(m,S.v[y])
            return f"match next({x}, s) {{ None => {{ unit }}, Some({q}) => {{ link({q}, {SOME(y)}, s) }}, }}",g
        def g(S):
            m=S.n(S.v[x])
            if m is not None: S.w(S.v[x],S.n(m))
        return f"match next({x}, s) {{ None => {{ unit }}, Some({q}) => {{ link({x}, next({q}, s), s) }}, }}",g
    def seq(s,lo=0,hi=2,depth=0):
        L=[s.lop(depth) for _ in range(s.r.randint(lo,hi))]
        def g(S):
            for _,h in L: h(S)
        return ' '.join(a+';' for a,_ in L)+' unit',g
    def cond(s):
        i=s.r.randrange(NP); return i,f'pick{i}'
    def loan(s,b): return f"loan_read({s.life}) {{ |s| {b} }}"
    def step(s):
        r=s.r
        if NOISE and r.random()<.5:
            s.code.append(r.choice(('ten();'*r.randint(1,4),'nop();'*r.randint(1,4),'odd(Option<u8>::None);','odd(Option<u8>::Some(u8(1)));')))
        t=r.randrange(17)
        if t==0:
            a,g=s.lop(); s.code.append(s.loan(a)+';'); s.steps.append(g)
        elif t<=4:
            i,c=s.cond(); A,ga=s.seq(1,2); B,gb=s.seq(0,1); m=r.randrange(5)
            if m==0: tx=f"if ({c}) {{ {s.loan(A)} }} else {{ {s.loan(B)} }};"
            elif m==1: tx=s.loan(f"if ({c}) {{ {A} }} else {{ {B} }}")+';'
            elif m==2: 
                q=s.f('o'); tx=f"let {q} = if ({c}) {{ Option<u8>::Some(u8(1)) }} else {{ Option<u8>::None }}; match {q} {{ None => {{ {s.loan(B)} }}, Some(z{q}) => {{ {s.loan(A)} }}, }};"
            else:
                fn=s.f('f'); ps=', '.join([f"pick{j}: bool" for j in range(NP)]+[f"{p}: ptr<Node>" for p in s.pv])
                bd={3:f"if (cc) {{ {A[:-5]} return unit; }} else {{ unit }}; {B}",4:f"if (cc) {{ {A[:-5]} return unit; }} else {{ {B[:-5]} return unit; }}"}[m]
                s.fns.append(f"fn {fn}(cc: bool, {ps}, s: ref<read,LifetimeDomain>) -> unit {{ {bd} }}\n")
                tx=s.loan(f"{fn}({c}, {', '.join([f'pick{j}' for j in range(NP)]+s.pv)}, s)")+';'
            if LOOP and r.random()<.5:
                n=r.choice((0,1,2)); w=s.f('i')
                tx=f"loop ({w} = u8(0)) {{ if ({w} < u8({n})) {{ {tx} continue({w} + u8(1)); }} else {{ break unit; }} }};"
                s.code.append(tx); s.steps.append(lambda S:[(ga if S.b[i] else gb)(S) for _ in range(n)])
            else: s.code.append(tx); s.steps.append(lambda S:(ga if S.b[i] else gb)(S))
        elif t<=7:
            i,c=s.cond(); x,y=r.choice(s.pv),r.choice(s.pv); p=s.f('p'); m=r.randrange(5)
            if m<=2:
                if m==0: tx=f"let {p} = if ({c}) {{ {x} }} else {{ {y} }};"
                else:
                    fn=s.f('f'); bd="if (c) { return x; } else { unit }; y" if m==1 else "if (c) { return x; } else { return y; }"
                    s.fns.append(f"fn {fn}(c: bool, x: ptr<Node>, y: ptr<Node>) -> ptr<Node> {{ {bd} }}\n"); tx=f"let {p} = {fn}({c}, {x}, {y});"
                g=lambda S:S.v.__setitem__(p,S.v[x if S.b[i] else y])
            else:
                tx=f"let {p} = match {s.loan(f'next({x}, s)')} {{ None => {{ {y} }}, Some(q{p}) => {{ q{p} }}, }};"
                def g(S):
                    m=S.n(S.v[x]); S.v[p]=S.v[y] if m is None else m
            s.code.append(tx); s.steps.append(g); s.pv.append(p)
        elif t<=10:
            # reads
            x=r.choice(s.pv); v=s.f('v'); m=r.randrange(2)
            if m==0:
                tx=f"let {v} = {s.loan(f'key({x}, s)')};"; g=lambda S:S.v.__setitem__(v,S.key(S.v[x]))
            else:
                tx=f"let {v} = match {s.loan(f'next({x}, s)')} {{ None => {{ u32(0) }}, Some(q{v}) => {{ {s.loan(f'key(q{v}, s)')} }}, }};"
                def g(S):
                    m=S.n(S.v[x]); S.v[v]=0 if m is None else S.key(m)
            s.code.append(tx+f" assert({v} == EXP_{v}_);"); s.steps.append(g); s.reads.append(v)
        elif t<=12 and s.own:
            s.free(r.choice(list(s.own)))
        elif t==13 and s.own:
            n=r.choice(list(s.own)); p,o=s.own[n]; q,w=s.f('p'),s.f('w')
            if r.random()<.5: tx=f"let Lease {{ p, o }} = relay(Lease {{ p: {p}, o: {o} }});"
            m=r.randrange(2)
            # receive through a renaming product
            T=s.f('T')
            if m==0:
                s.fns.append(f"struct {T} {{ {q}: ptr<Node>, {w}: Allocation }}\nfn m{T}(l: Lease) -> {T} {{ let Lease {{ p, o }} = l; {T} {{ {w}: o, {q}: p }} }}\n")
                tx=f"let {T} {{ {q}, {w} }} = m{T}(relay(Lease {{ p: {p}, o: {o} }}));"
            else:
                l=s.f('life')
                s.fns.append(f"struct {T} {{ {q}: ptr<Node>, {l}: LifetimeDomain, {w}: Allocation }}\nfn m{T}(f: Full) -> {T} {{ let Full {{ life, p, o }} = f; {T} {{ {w}: o, {q}: p, {l}: life }} }}\n")
                tx=f"let {T} {{ {q}, {l}, {w} }} = m{T}(relayf(Full {{ life: {s.life}, p: {p}, o: {o} }}));"; s.life=l
            s.code.append(tx); s.steps.append(lambda S:S.v.__setitem__(q,S.v[p])); s.pv.append(q); s.own[n]=(q,w)
        elif t==14:
            l=s.f('life'); s.code.append(f"let {l} = {r.choice(('pass','scratch'))}({s.life});"); s.life=l; s.steps.append(lambda S:None)
        elif t==15:
            A,g1=s.seq(1,1); B,g2=s.seq(1,1); known=r.random()<.5; q=s.f('z')
            s.code.append(f"let {q} = {'Option<u8>::None' if known else 'Option<u8>::Some(u8(1))'}; match {q} {{ None => {{ {s.loan(A)} }}, Some(y{q}) => {{ {s.loan(B)} }}, }};"); s.steps.append(g1 if known else g2)
        elif t==16 and s.own:
            n=r.choice(list(s.own)); p,o=s.own[n]; i,c=s.cond(); A,ga=s.seq(0,1); B,gb=s.seq(0,1); L=s.life
            fr=lambda k:f"let e{k} = loan_exclusive_read({L}) {{ |e| destroy({p}, e) }}; deallocate({o}, erase_slot<Node>(e{k}));"
            s.code.append(f"if ({c}) {{ {s.loan(A)}; {fr(s.f('e'))} }} else {{ {s.loan(B)}; {fr(s.f('e'))} }};"); del s.own[n]
            def g(S): (ga if S.b[i] else gb)(S); S.kill(S.v[p],n)
            s.steps.append(g)
    def free(s,n,safe=False):
        p,o=s.own.pop(n)
        if not safe and s.r.random()<.25: p=s.r.choice(s.pv)
        if s.r.random()<.5:
            l=s.f('life'); s.code.append(f"let {l} = drop({s.life}, {p}, {o});"); s.life=l
        else:
            k=s.f('e'); s.code.append(f"let {k} = loan_exclusive_read({s.life}) {{ |e| destroy({p}, e) }}; deallocate({o}, erase_slot<Node>({k}));")
        s.steps.append(lambda S:S.kill(S.v[p],n))
    def build(s):
        for _ in range(s.r.randint(2,6)): s.step()
        for n in list(s.own): s.free(n,True)
        out={}; bad=[]
        for b in itertools.product((0,1),repeat=NP):
            S=Sim(b,s.names)
            try:
                for g in s.steps: g(S)
            except Bad as e: bad.append((b,str(e)))
            out[b]=S.v
        code='\n'.join(s.code)
        for v in s.reads:
            def ex(pre):
                if len(pre)==NP: return f"u32({out[pre].get(v,77)})"
                return f"if (pick{len(pre)}) {{ {ex(pre+(1,))} }} else {{ {ex(pre+(0,))} }}"
            code=code.replace(f"assert({v} == EXP_{v}_);",f"let x{v} = {ex(())}; assert({v} == x{v});")
        hdr="fn main() -> unit {\n"+''.join(f"let pick{i} = chance();\n" for i in range(NP))+nodes(s.names)+"let life = lifetime_domain();\n"+''.join(node(n,i+1) for i,n in enumerate(s.names))
        return PRE+''.join(s.fns)+hdr+code+f"\nfinalize_domain({s.life})\n}}\n",bad
class Sim:
    def __init__(s,b,names): s.b=b; s.v={n:n for n in names}; s.l={n:None for n in names}; s.dead=set(); s.kk={n:i+1 for i,n in enumerate(names)}
    def c(s,x):
        if x in s.dead: raise Bad('stale '+x)
        return x
    def n(s,x): return s.l[s.c(x)]
    def w(s,x,y): s.l[s.c(x)]=y
    def key(s,x): return s.kk[s.c(x)]
    def kill(s,x,n):
        s.c(x)
        if x!=n: raise Bad('mismatch')
        s.dead.add(x)
def job(seed,nat=True):
    src,bad=G(seed).build(); d=f'/tmp/w/r/{os.getpid()}'; os.makedirs(d,exist_ok=True); p=f'{d}/x.nl'; open(p,'w').write(src)
    r=run([F,'--check',p]); dg=re.search(r'\[([\w-]+)\]',r.stderr); dg=dg.group(1) if dg else r.stderr[-60:]
    if r.returncode not in (0,3,4): return seed,'CRASH',str(r.returncode)
    if r.returncode: return seed,('badrej ' if bad else 'okrej ')+dg,None
    if bad: return seed,'FALSEACCEPT',bad
    if not nat: return seed,'ok',None
    r=run([F,'--emit-c17-to',f'{d}/x.c',p])
    if r.returncode: return seed,'ok-noemit '+(re.search(r'\[([\w-]+)\]',r.stderr) or ['','?'])[1],None
    r=run(['gcc-14','-std=c17','-O1','-Wall','-Wextra','-Werror','-pedantic-errors','-fsanitize=address,undefined','-fno-sanitize-recover=all','-fno-builtin-malloc','-fno-builtin-free',f'{d}/x.c','/tmp/w/mask.c','-Wl,--wrap=malloc,--wrap=free','-o',f'{d}/x'])
    if r.returncode: return seed,'CCFAIL',r.stderr[:300]
    for m in range(1<<NP):
        q=run([f'{d}/x'],env=dict(os.environ,MASK=str(m)))
        if q.returncode or q.stderr: return seed,'NATIVEBAD',(m,q.returncode,q.stderr[:300])
    return seed,'ok-native',None
if __name__=='__main__':
    a,b=int(sys.argv[1]),int(sys.argv[2]); t=time.time(); C=collections.Counter()
    with cf.ProcessPoolExecutor(4) as ex:
        for s,k,x in ex.map(job,range(a,b),chunksize=8):
            C[k]+=1
            if k.split()[0] in('FALSEACCEPT','CRASH','CCFAIL','NATIVEBAD') and C[k]<=6: print(s,k,x,flush=True)
    for k,v in C.most_common(): print(v,k)
    print(round(time.time()-t),'s')
