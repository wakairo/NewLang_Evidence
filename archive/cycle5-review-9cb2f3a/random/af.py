"""Cycle 5 stage A: random programs that allocate anywhere (nested, in a row, in loops, IF and MATCH arms, helpers), share or split
Domains, free in random order, and leave by return/break/continue. An independent evaluator runs every input with every allocation
failure. Half of the seeds get one broken responsibility. Usage: af.py COMPILER FROM TO"""
import random,subprocess,sys,os,collections
from concurrent.futures import ThreadPoolExecutor
class Bad(Exception): pass
class Heap:
    def __init__(s,mode): s.n=0; s.mode=mode; s.nodes=[]; s.doms=[]; s.log=[]
    def dom(s): d=[True]; s.doms.append(d); return d
    def fin(s,d):
        if not d[0] or any(x['dom'] is d and x['live'] for x in s.nodes): raise Bad('fin')
        d[0]=False
    def alloc(s):
        s.n+=1; k,after=s.mode
        if k and (s.n>=k if after else s.n==k): return None
        x=dict(id=len(s.nodes),live=False,mem=True,dom=None,p=0,q=0); s.nodes.append(x); return x
    def init(s,x,d,p,q):
        if not d[0]: raise Bad('init')
        x.update(live=True,dom=d,p=p,q=q)
    def rd(s,x,d,f):
        if not x['live'] or x['dom'] is not d or not d[0]: raise Bad('rd')
        return x[f]
    def wr(s,x,d,f,v): s.rd(x,d,f); x[f]=v
    def free(s,x,d):
        if not x['live'] or x['dom'] is not d or not x['mem'] or not d[0]: raise Bad('free')
        x['live']=x['mem']=False; s.log.append(x['id'])
    def end(s):
        if any(x['mem'] for x in s.nodes) or any(d[0] for d in s.doms): raise Bad('leak')
def dv(a,b):
    if b==0: raise Bad('div')
    return a//b
KS=[0,1,2,3,7,100,199,200,255]
class G:
    def __init__(s,seed):
        s.r=random.Random(seed); s.k=[]; s.p=[]; s.d=1; s.c=0; s.live=[]; s.doms=[]; s.loop=None; s.v=['x']; s.acc=s.r.random()<.7
        s.bug=seed%2; s.bugs=0; s.depth=0; s.sites=0
        s.o('let t = u8(1);','t=1')
        for _ in range(s.r.randrange(2,5)): s.st()
        s.o('t','H.end(); return t')
    def o(s,k,p): s.k.append(' '*s.d+k); s.p.append(' '*s.d+p)
    def f(s,a): s.c+=1; return a+str(s.c)
    def e(s):
        if s.r.random()<.4: k=s.r.choice(KS); return f'u8({k})',str(k)
        v=s.r.choice(s.v[-4:]); return v,v
    def cond(s):
        if s.r.random()<.5: k=s.r.randrange(4); return f'n < usize({k})',f'n<{k}'
        v=s.r.choice(s.v[-4:]); k=s.r.choice(KS); op=s.r.choice(['<','==','>']); return f'{v} {op} u8({k})',f'{v}{op}{k}'
    def B(s,p=.12):
        if s.bug and s.bugs<1 and s.r.random()<p: s.bugs+=1; return True
        return False
    def drop(s,x,fin=True):
        n,d,own=x
        if s.B(): 
            z=s.r.random()
            if z<.5: return           # leak
            if own and z<.75: s.o(f'finalize_domain({d});',f'H.fin({d})')   # early finalize
            elif len(s.live)>1: 
                y=[l for l in s.live if l is not x][0]; d2=y[1]; s.dropn(n,d2); own and s.o(f'finalize_domain({d});',f'H.fin({d})'); return
        s.dropn(n,d)
        if s.B(.06): s.dropn(n,d)
        if s.B(.08): s.use(n,d)
        if own: s.o(f'finalize_domain({d});',f'H.fin({d})')
    def dropn(s,n,d):
        a=s.f('e'); s.o(f'let {a} = loan_exclusive_read({d}) {{ |z| destroy(p{n}, z) }}; let r{a} = erase_slot<Node>({a}); deallocate(a{n}, r{a});',f'H.free({n},{d})')
    def dropall(s,xs):
        xs=list(xs); s.r.shuffle(xs)
        for x in xs: s.drop(x)
    def use(s,n,d):
        v=s.f('v'); f=s.r.choice('pq'); s.o(f'let {v} = loan_read({d}) {{ |s| let r = ref_from_ptr(read, p{n}, s); read(r@{f}) }};',f'{v}=H.rd({n},{d},"{f}")'); s.v.append(v)
    def setn(s,n,d):
        e=s.e(); f=s.r.choice('pq'); s.o(f'loan_read({d}) {{ |s| let w = ref_from_ptr(write, p{n}, s); store(w@{f}, {e[0]}) }};',f'H.wr({n},{d},"{f}",{e[1]})')
    def st(s):
        q=s.r.random()
        if q<.33 and s.depth<5 and s.sites<9: s.alloc()
        elif q<.45 and s.live: s.use(*s.r.choice(s.live)[:2])
        elif q<.58 and s.live: s.setn(*s.r.choice(s.live)[:2])
        elif q<.66: e=s.e(); s.o(f'loan_write(t) {{ |r| store(r, {e[0]}) }};',f't={e[1]}')
        elif q<.72 :
            v=s.f('v'); a=s.r.choice(s.v[-4:]); 
            if s.bug and s.bugs==0 and s.r.random()<.3: s.o(f'let {v} = u8(100) / {a};',f'{v}=dv(100,{a})')
            else: s.o(f'let {v} = if ({a} == u8(0)) {{ u8(3) }} else {{ u8(100) / {a} }};',f'{v}=3 if {a}==0 else dv(100,{a})')
            s.v.append(v)
        elif q<.86: s.iff()
        elif not s.loop and s.depth<4: s.lp()
        else: e=s.e(); v=s.f('v'); s.o(f'let {v} = {e[0]};',f'{v}={e[1]}'); s.v.append(v)
    def body(s,n):
        sv=s.v[:]
        for _ in range(n): s.st()
        return sv
    def leave(s):
        z=s.r.random(); e=s.e()
        if s.loop and z<.6:
            i,base=s.loop; s.dropall(s.live[base:])
            if z<.3: s.o('break unit;','break')
            else: s.o(f'continue({i} + usize(1));',f'{i}+=1; continue')
        else: s.dropall(s.live); s.o(f'return {e[0]};',f'H.end(); return {e[1]}')
    def iff(s):
        c=s.cond(); s.o(f'if ({c[0]}) {{',f'if {c[1]}:'); s.d+=1; s.depth+=1; sv=s.body(s.r.randrange(1,3))
        if s.r.random()<.35: s.leave()
        else: s.o('unit','pass')
        s.v=sv; s.d-=1; s.o('} else {','else:'); s.d+=1
        if s.r.random()<.4: sv=s.body(1); s.v=sv
        s.o('unit','pass'); s.d-=1; s.depth-=1; s.o('};','pass')
    def lp(s):
        i=s.f('i'); s.loop=(i,len(s.live)); sv=s.v[:]; s.depth+=1
        s.o(f'loop ({i} = usize(0)) {{',f'{i}=0'); s.p.append(' '*s.d+'while True:'); s.d+=1; s.o(f'if ({i} < n) {{',f'if {i}<n:'); s.d+=1
        s.body(s.r.randrange(1,4)); s.o(f'continue({i} + usize(1));',f'{i}+=1; continue'); s.d-=1; s.o('} else { break unit; }','else: break'); s.d-=1
        s.o('};','pass'); s.depth-=1; s.loop=None; s.v=sv
    def alloc(s):
        s.sites+=1; n=s.f('n'); own=not s.live or s.r.random()<.5; d=s.f('d') if own else s.r.choice(s.live)[1]
        s.o(f'match try_allocate_one<Node>() {{ None => {{',f'{n}=H.alloc()'); s.p.append(' '*s.d+f'if {n} is None:'); s.d+=1; s.depth+=1
        sv=s.v[:]
        if s.r.random()<.25: s.body(1); s.v=sv[:]
        if s.r.random()<.12: s.leave()
        else: s.o('unit','pass')
        s.v=sv[:]
        s.d-=1; s.o(f'}}, Some(g{n}) => {{','else:'); s.d+=1
        if own: s.o(f'let {d} = lifetime_domain();',f'{d}=H.dom()')
        a,b=s.e(),s.e()
        s.o(f'let OneBacking {{ allocation, raw }} = g{n}; let a{n} = allocation; let s{n} = into_slot<Node>(raw); let p{n} = loan_read({d}) {{ |s| initialize(s{n}, Node {{ p: {a[0]}, q: {b[0]} }}, s) }};',f'H.init({n},{d},{a[1]},{b[1]})')
        x=(n,d,own); s.live.append(x)
        # an owner of a shared Domain must outlive its guests: nested scopes give that here
        s.body(s.r.randrange(0,4))
        s.live.remove(x); s.drop(x)
        s.o('unit','pass'); s.v=sv; s.d-=1; s.depth-=1; s.o('}, };','pass')
def fix(g):
    # leaving through dropall frees guests and owners in random order: finalize would come early, so order owners last
    return g
_da=G.dropall
def dropall(s,xs):
    xs=list(xs); s.r.shuffle(xs)
    if s.bug and s.bugs==0 and s.r.random()<.1: s.bugs+=1; return _da(s,xs)
    out=[]
    for x in xs:                                    # free every guest before the owner of its Domain ends
        n,d,own=x; out.append(x)
    own=[x for x in out if x[2]]; guest=[x for x in out if not x[2]]
    for x in guest: s.drop(x)
    for x in own: s.drop(x)
G.dropall=dropall
def one(a):
    seed,N=a; g=G(seed); ns=dict(dv=dv); exec('def f(H,x,n):\n'+'\n'.join(g.p),ns); f=ns['f']
    paths=[]; bad=0; big=0
    for n in range(4):
        for x in (0,1,2,3,7,8,100,199,200,254,255,50):
            modes=[(0,0)]; H=Heap((0,0))
            try: r=f(H,x,n)
            except Bad: bad+=1; continue
            big=max(big,H.n); modes+=[(k,af) for k in range(1,min(H.n,40)+1) for af in (0,1)]
            if x in(1,200): paths.append((n,x,0,0,r,H.n,list(H.log)))
            for m in modes[1:]:
                H=Heap(m)
                try: r=f(H,x,n)
                except Bad: bad+=1; continue
                if x in(1,200): paths.append((n,x,*m,r,H.n,list(H.log)))
    b=f'w/{N[-12:-9].strip("/")}{seed}'
    head='struct Node { p: u8, q: u8 }\nfn f(x: u8, n: usize) -> u8 {\n'+'\n'.join(g.k)+'\n}\n'
    # one main per (n,x): results are observed through asserts chosen from the evaluator
    cases=sorted({(p[0],p[1]) for p in paths}) or [(2,1)]
    open(b+'.nl','w').write(head+'fn main() -> unit { '+''.join(f'let r{n}_{x} = f(u8({x}), usize({n})); ' for n,x in cases[:8])+'unit }\n')
    q=subprocess.run([N,b+'.nl'],capture_output=True,text=True); err=q.stderr
    if q.returncode:
        if q.returncode>100 or 'error(' not in err: return seed,'CRASH',bad,err[:200]
        code=err[err.find('['):err.find(']')+1]
        if not bad or 1: 
            if bad: os.remove(b+'.nl')
        return seed,'reject',bad,code
    if bad: return seed,'UNSOUND',bad,''
    if g.sites==0: os.remove(b+'.nl'); return seed,'noalloc',0,''
    # native per path
    for n,x,rv in sorted({(p[0],p[1],p[4]) for p in paths if p[:2] in cases[:8]}):
        exp=[p for p in paths if p[:2]==(n,x) and p[4]==rv]
        t=head+f'fn main() -> unit {{ let r = f(u8({x}), usize({n})); assert(r == u8({rv})); unit }}\n'
        open(b+'m.nl','w').write(t); q=subprocess.run([N,b+'m.nl'],capture_output=True,text=True)
        if q.returncode: return seed,'SPLIT',0,q.stderr[:150]
        open(b+'.c','w').write(q.stdout)
        c=subprocess.run(['gcc-14','-std=c17','-O1','-Wall','-Wextra','-Werror','-pedantic','-Wl,--wrap=malloc,--wrap=free',b+'.c','wrap.o','-o',b],capture_output=True,text=True)
        if c.returncode: return seed,'CCFAIL',0,c.stderr[:300]
        for p in exp:
            e=dict(os.environ,FAILN=str(p[2]),FAILAFTER=str(int(p[3])))
            r=subprocess.run([b],env=e,capture_output=True,text=True); want=f'{p[5]}:'+''.join(f'{i},' for i in p[6])
            if r.returncode or r.stderr.strip()!=want: return seed,'WRONG',0,f'{p} got rc{r.returncode} {r.stderr[:100]} want {want}'
    for s in('.nl','m.nl','.c',''): os.remove(b+s)
    return seed,'native',0,len(paths)
open('wrap.c','w').write('''#include <stdio.h>
#include <stdlib.h>
void*__real_malloc(size_t);void __real_free(void*);static long n;static void*p[4096];static int a,l,L[4096];
static void __attribute__((destructor)) rep(void){fprintf(stderr,"%ld:",n);for(int i=0;i<l;i++)fprintf(stderr,"%d,",L[i]);for(int i=0;i<a;i++)if(p[i])fprintf(stderr,"LEAK%d",i);}
void*__wrap_malloc(size_t s){n++;long k=atol(getenv("FAILN"));int f=atoi(getenv("FAILAFTER"));if(k&&(f?n>=k:n==k))return 0;return p[a++]=__real_malloc(s);}
void __wrap_free(void*q){if(!q)return;for(int i=a;i--;)if(p[i]==q){p[i]=0;L[l++]=i;__real_free(q);return;}fprintf(stderr,"BADFREE");abort();}
''')
if __name__=='__main__':
    subprocess.run(['gcc-14','-O1','-c','wrap.c'],check=True)
    N,a,b=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
    with ThreadPoolExecutor(4) as ex: R=list(ex.map(one,[(s,N) for s in range(a,b)]))
    print(collections.Counter((r[1],'illegal' if r[2] else 'legal') for r in R),'paths',sum(r[3] for r in R if r[1]=='native'))
    for l in(0,1): print(['legal','illegal'][l],collections.Counter(r[3] for r in R if r[1]=='reject' and bool(r[2])==bool(l)).most_common(14))
    for r in [r for r in R if r[1] in('UNSOUND','CRASH','SPLIT','WRONG','CCFAIL')][:10]: print(r)
    print('legal rejects',[(r[0],r[3]) for r in R if r[1]=='reject' and not r[2] and r[0]%2==0])
