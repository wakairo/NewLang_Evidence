#!/usr/bin/env python3
"""follow.py SEED COUNT NEW [OLD]: random callers of functions that only follow pointers (#2596, stage 3).
Three nodes, two Domains, links between the nodes, copies of pointers, a pointer chosen by a bool, refs held open over
a call, nodes that end or are made again in the middle, calls under the wrong Domain. The functions read, write, link,
unlink and call each other, up to three deep. After a call the caller uses what it knows: an addition that fits only
when the value is at most K. A model runs both values of the bool: a use of an ended node, of a node of the other
Domain, or a sum that does not fit, makes the program wrong. Accepted programs run under ASan, and their sum is compared.
OWN=1 adds owners chosen by the bool (kept, or made again) and owners carried by a loop that calls one of the functions.
WITHOUT=names leaves out kinds of steps."""
import collections,os,random,re,subprocess,sys,tempfile
from concurrent.futures import ThreadPoolExecutor
M=2**64-1
D='d: ref<read,LifetimeDomain>'
# name: (pointer parameters, number parameters, gives a number, text, the same in the model)
def rd(W,p,dom): W.use(p,dom); return W.n[p]
class W:
    def __init__(s,c): s.c=c; s.n={}; s.dom={}; s.live=set(); s.bad=None
    def use(s,p,d):
        if p is None or p not in s.live: s.fail('ended')
        elif s.dom[p]!=d: s.fail('other Domain')
    def fail(s,w):
        if s.bad is None: s.bad=w
        raise Stop
class Stop(Exception): pass
def R(x): return f'let r = ref_from_ptr(read, {x}, d); '
def far_(W,p,d):
    n=rd(W,p,d)['next']; return None if n is None else n
def m_get(W,d,p): return rd(W,p,d)['a']
def m_getb(W,d,p): return rd(W,p,d)['b']
def m_set(W,d,p,v): rd(W,p,d)['a']=v
def m_setb(W,d,p,v): rd(W,p,d)['b']=v
def m_far(W,d,p): n=far_(W,p,d); return 0 if n is None else m_get(W,d,n)
def m_setfar(W,d,p,v):
    n=far_(W,p,d)
    if n is not None: m_set(W,d,n,v)
def m_join(W,d,p,q): rd(W,p,d)['next']=q
def m_cut(W,d,p): rd(W,p,d)['next']=None
def m_copy(W,d,p,q): x=m_get(W,d,q); m_set(W,d,p,x)
def m_swap(W,d,p,q): W.use(p,d); W.use(q,d); x=W.n[p]['a']; y=W.n[q]['a']; W.n[p]['a']=y; W.n[q]['a']=x
def m_setget(W,d,p,q,v): m_set(W,d,p,v); return m_get(W,d,q)
def m_getset(W,d,p,q,v): x=m_get(W,d,q); m_set(W,d,p,v); return x
def m_hop(W,d,p): n=far_(W,p,d); return 0 if n is None else m_far(W,d,n)
def m_pull(W,d,p): m_set(W,d,p,m_far(W,d,p))
def m_past(W,d,p,q): 
    W.use(q,d); m_setfar(W,d,p,7); return W.n[q]['a']
def m_carry(W,d,p,q): m_join(W,d,p,q); m_setfar(W,d,p,6)
F={
'get':(1,0,1,'%s read(r@a)'%R('p'),m_get),'getb':(1,0,1,'%s read(r@b)'%R('p'),m_getb),
'set':(1,1,0,'let w = ref_from_ptr(write, p, d); store(w@a, v)',m_set),'setb':(1,1,0,'let w = ref_from_ptr(write, p, d); store(w@b, v)',m_setb),
'far':(1,0,1,R('p')+'match read(r@next) { None => { usize(0) }, Some(n) => { get(n, d) }, }',m_far),
'setfar':(1,1,0,R('p')+'match read(r@next) { None => { unit }, Some(n) => { set(n, v, d) }, }',m_setfar),
'join':(2,0,0,'let w = ref_from_ptr(write, p, d); store(w@next, Option<ptr<Node>>::Some(q))',m_join),
'cut':(1,0,0,'let w = ref_from_ptr(write, p, d); store(w@next, Option<ptr<Node>>::None)',m_cut),
'copy':(2,0,0,'let x = get(q, d); set(p, x, d)',m_copy),
'swapa':(2,0,0,'let w = ref_from_ptr(write, p, d); let u = ref_from_ptr(write, q, d); let x = read(w@a); let y = read(u@a); store(w@a, y); store(u@a, x)',m_swap),
'setget':(2,1,1,'let o = set(p, v, d); get(q, d)',m_setget),'getset':(2,1,1,'let x = get(q, d); let o = set(p, v, d); x',m_getset),
'hop':(1,0,1,R('p')+'match read(r@next) { None => { usize(0) }, Some(n) => { far(n, d) }, }',m_hop),
'pull':(1,0,0,'let x = far(p, d); set(p, x, d)',m_pull),
'past':(2,0,1,R('q')+'let o = setfar(p, usize(7), d); read(r@a)',m_past),
'carry':(2,0,0,'let o = join(p, q, d); setfar(p, usize(6), d)',m_carry)}
ORDER=list(F)
def text(n):
    np,nv,g,t,_=F[n]; return f'fn {n}({", ".join([*["p: ptr<Node>","q: ptr<Node>"][:np],*["v: usize"][:nv],D])}) -> {"usize" if g else "unit"} {{ {t} }}'
EASY='EASY' in os.environ   # fewer steps, and no function that follows one pointer twice: more callers that the summaries alone decide
OUT=set(os.environ.get('WITHOUT','').split(','))
def make(seed):
    r=random.Random(f'follow {seed}'); two=r.random()<.35; Ws=[W(False),W(True)]; L=[]; acc=[]; k=[0]
    dom={'x':'d1','y':'d1','z':'d2' if two else 'd1'}; val={n:(r.randrange(9),r.randrange(9)) for n in 'xyz'}
    names={n:(n,n) for n in 'xyz'}       # a name in the program: the node it means, for each bool
    cur={n:n for n in 'xyz'}; ended=set(); maybe=set()
    for w in Ws:
        for n in 'xyz': w.n[n]={'a':val[n][0],'b':val[n][1],'next':None}; w.dom[n]=dom[n]; w.live.add(n)
    def each(f):
        o=[]
        for w in Ws:
            if w.bad: o.append(None); continue
            try: o.append(f(w))
            except Stop: o.append(None)
        return o
    def new(p): k[0]+=1; return p+str(k[0])
    def nd(p,w): return names[p][w.c]
    def pick():
        good=[p for p in names if not(set(names[p])&ended)]; return r.choice(list(names) if r.random()<.06 or not good else good)
    def domain(ps):
        d=dom[names[ps[0]][0][0]]; return d if r.random()>.03 else 'd1' if d=='d2' else 'd2'
    def use(v,vals):
        vs=[x for x in vals if x is not None]
        if not vs: return
        K=max(vs); K-=r.random()<.1
        K+=r.random()<.2
        if K<0: return
        t=new('t'); L.append(f'let {t} = {v} + usize({M-K});')
        for w,x in zip(Ws,vals):
            if x is not None and x>K and not w.bad: w.bad='does not fit'
    def call(s='s'):
        f=r.choice([f for f in ORDER if f not in('hop','pull')] if EASY else ORDER); np,nv,g,_,m=F[f]; ps=[pick() for _ in range(np)]; d=domain(ps)
        same=[p for p in names if dom[names[p][0][0]]==dom[names[ps[0]][0][0]]]
        if np==2 and r.random()<.9 and ps[1] not in same: ps[1]=r.choice(same)
        v=[r.randrange(12)]*nv; return f,ps,d,v,g,f'{f}({", ".join([*ps,*[f"usize({x})" for x in v],s])})',(lambda w:m(w,d,*[nd(p,w) for p in ps],*v))
    memo={n:'m'+n for n in 'xyz'}
    for _ in range(r.randint(2,4) if EASY else r.randint(3,8)):
        q=r.random()
        if 'OWN' in os.environ and r.random()<.3:
            b=r.choice('xyz'); p=cur[b]; d=dom[b]
            if p is None: continue
            h=new('h'); e=new('e'); n=new('p'); m2=new('mm'); n0=new('nn')
            if r.random()<.5:                       # chosen: kept, or made again
                nv=(r.randrange(9),r.randrange(9)); t1=f'Hold {{ at: {p}, mem: {memo[b]} }}'
                t2=f'let {e} = loan_exclusive_read({d}) {{ |t| destroy({p}, t) }}; let {n0} = loan_read({d}) {{ |s| initialize({e}, Node {{ a: usize({nv[0]}), b: usize({nv[1]}), next: Option<ptr<Node>>::None }}, s) }}; Hold {{ at: {n0}, mem: {memo[b]} }}'
                L.append(f'let {h} = if (c) {{ {t2} }} else {{ {t1} }};'); old=names[p]; nn=b+n0
                def mk(w):
                    if w.c: w.live.discard(old[1]); w.n[nn]={'a':nv[0],'b':nv[1],'next':None}; w.dom[nn]=d; w.live.add(nn)
                each(mk); dom[nn]=d; ended.add(old[1]); names[n]=(old[0],nn); 
                if old[0]==old[1]: ended.add(old[0]); maybe.add(old[0])
            else:                                    # carried by a loop that calls one of the functions for it
                f,ps,dd,v,g,t,m=call(); 
                if dd!=d: continue
                a1=new('q'); t=t.replace('('+ps[0],'('+a1,1); o1=new('oo'); y=names[p]; ps0=ps[1:]
                L.append(f'let {h} = loop (i = usize(0), k = Hold {{ at: {p}, mem: {memo[b]} }}) {{ if (i >= usize(2)) {{ break k; }} else {{ unit }}; let Hold {{ at: {a1}, mem: {n0} }} = k; let {o1} = loan_read({d}) {{ |s| {t} }}; continue(i + usize(1), Hold {{ at: {a1}, mem: {n0} }}); }};')
                def go(w):
                    for _ in 'ab': F[f][4](w,d,y[w.c],*[nd(x,w) for x in ps0],*v)
                each(go); names[n]=y
            L.append(f'let Hold {{ at: {n}, mem: {m2} }} = {h};'); cur[b]=n; memo[b]=m2; continue
        if q<.52:
            f,ps,d,v,g,t,m=call(); n=new('v'); L.append(f'let {n} = loan_read({d}) {{ |s| {t} }};'); o=each(m)
            if g: acc.append((n,o)); r.random()<(.25 if EASY else .7) and use(n,o)
        elif q<.64 and 'held' not in OUT:       # a ref held open over a call
            b=pick(); f,ps,d,v,g,t,m=call(); d0=dom[names[b][0][0]]; n=new('v')
            if d0!=d: continue
            L.append(f'let {n} = loan_read({d}) {{ |s| let r = ref_from_ptr(read, {b}, s); let e = read(r@a); let o = {t}; {r.choice(["read(r@a)","e"]) } }};')
            last=L[-1].endswith('read(r@a) };')
            def go(w): w.use(nd(b,w),d); e=w.n[nd(b,w)]['a']; m(w); return w.n[nd(b,w)]['a'] if last else e
            o=each(go); acc.append((n,o)); use(n,o)
        elif q<.72: n=new('p'); b=pick(); names[n]=names[b]; L.append(f'let {n} = {b};')
        elif q<.80 and 'choice' not in OUT:
            a,b=pick(),pick()
            if dom[names[a][0][0]]!=dom[names[b][0][0]]: continue
            n=new('p'); L.append(f'let {n} = if (c) {{ {a} }} else {{ {b} }};'); names[n]=(names[b][0],names[a][1])
        elif q<.90 and 'end' not in OUT:        # a node ends, or is made again in its place
            b=r.choice('xyz')
            if cur[b] is None: continue
            p=cur[b]; again=r.random()<.5; e=new('e'); d=dom[b]; L.append(f'let {e} = loan_exclusive_read({d}) {{ |t| destroy({p}, t) }};')
            gone=names[p]; each(lambda w:w.live.discard(gone[w.c])); ended.update(gone)
            if again:
                n=b+new('_')[1:]; nv=(r.randrange(9),r.randrange(9)); L.append(f'let {n} = loan_read({d}) {{ |s| initialize({e}, Node {{ a: usize({nv[0]}), b: usize({nv[1]}), next: Option<ptr<Node>>::None }}, s) }};')
                def mk(w): w.n[n]={'a':nv[0],'b':nv[1],'next':None}; w.dom[n]=d; w.live.add(n)
                each(mk); names[n]=(n,n); cur[b]=n
            else: L.append(f'deallocate({memo[b]}, erase_slot<Node>({e}));'); cur[b]=None
        elif 'link' not in OUT:                 # the caller reads the link itself and gives it on
            b=pick(); d=dom[names[b][0][0]]; n=new('l'); u=new('v'); fn=r.choice(['get','far','getb'])
            L.append(f'let {n} = loan_read({d}) {{ |s| let r = ref_from_ptr(read, {b}, s); read(r@next) }};')
            L.append(f'let {u} = match {n} {{ None => {{ usize(1) }}, Some(g) => {{ loan_read({d}) {{ |s| {fn}(g, s) }} }}, }};')
            def go(w):
                w.use(nd(b,w),d); g=w.n[nd(b,w)]['next']; return 1 if g is None else F[fn][4](w,d,g)
            o=each(go); acc.append((u,o)); r.random()<(.25 if EASY else 1) and use(u,o)
    bad=next((w.bad for w in Ws if w.bad),None)
    end=lambda p,b:f'let f{p} = loan_exclusive_read({dom[b]}) {{ |t| destroy({p}, t) }}; deallocate({memo[b]}, erase_slot<Node>(f{p}));'
    fin='finalize_domain(d1); finalize_domain(d2);'
    T=['let d1 = lifetime_domain(); let d2 = lifetime_domain();']
    for i,b in enumerate('xyz'):
        undo=' '.join(f'let u{a} = loan_exclusive_read({dom[a]}) {{ |t| destroy({a}, t) }}; deallocate(m{a}, erase_slot<Node>(u{a}));' for a in 'xyz'[:i])
        T.append(f'let g{b} = match try_allocate_one<Node>() {{ None => {{ {undo} {fin} return usize(999); }}, Some(g) => {{ g }}, }}; let OneBacking {{ allocation: m{b}, raw: w{b} }} = g{b}; let i{b} = into_slot<Node>(w{b}); let {b} = loan_read({dom[b]}) {{ |s| initialize(i{b}, Node {{ a: usize({val[b][0]}), b: usize({val[b][1]}), next: Option<ptr<Node>>::None }}, s) }};')
    T+=L; T+=[end(cur[b],b) for b in 'xyz' if cur[b]]; T.append(fin); s='usize(0)'; i=0
    for n,_ in acc[:12]: T.append(f'let a{i}_ = {{ {n} % usize(100) }} + {s};' ); s=f'a{i}_'; i+=1
    T.append(s); used=set(re.findall(r'\b(\w+)\(',' '.join(T)))&set(F)
    while True:
        more={g for f in used for g in re.findall(r'\b(\w+)\(',F[f][3]) if g in F}|used
        if more==used: break
        used=more
    t='struct Node { a: usize, b: usize, next: Option<ptr<Node>> }\nstruct Hold { at: ptr<Node>, mem: Allocation }\n'+'\n'.join(text(f) for f in ORDER if f in used)+'\nexport(c) fn go(c: bool) -> usize {\n  '+'\n  '.join(T)+'\n}\n'
    return bad,t,None if bad else [sum(o[i]%100 for _,o in acc[:12]) for i in (0,1)]
def ask(comp,f):
    q=subprocess.run([comp,'--check',f],capture_output=True,text=True,timeout=60); m=re.search(r'\[([A-Z0-9-]+)\]:',q.stderr); return 'ok' if q.returncode==0 else m[1] if m else str(q.returncode)
MAIN='#include <stdio.h>\n#include "l.h"\nint main(void){printf("%zu %zu\\n",go(0),go(1));return 0;}\n'
def one(a):
    seed,V,run=a; bad,t,want=make(seed)
    with tempfile.TemporaryDirectory() as d:
        open(d+'/a.nl','w').write(t); o=[ask(v,d+'/a.nl') for v in V]; ran=''
        if run and o[0]=='ok' and not bad:
            q=subprocess.run([V[0],'--emit-c-library','l','a.nl'],cwd=d,capture_output=True,text=True)
            if q.returncode: return seed,bad,o,'NO C '+q.stderr[:150]
            open(d+'/m.c','w').write(MAIN); q=subprocess.run('gcc -std=gnu17 -w -fsanitize=address,undefined -fno-sanitize-recover=all -I. m.c l*.c -o m && ./m',shell=True,cwd=d,capture_output=True,text=True)
            ran='ran' if q.returncode==0 and q.stdout.split()==[str(x) for x in want] else f'WRONG VALUE {q.stdout} {want} {q.stderr[:200]}'
    return seed,bad,o,ran
if __name__=='__main__':
    if sys.argv[1]=='show': print(make(int(sys.argv[2]))[1]); sys.exit()
    s,n=map(int,sys.argv[1:3]); V=[os.path.abspath(x) for x in sys.argv[3:]]; E=int(os.environ.get('RUN','8')); C=collections.Counter
    X=list(ThreadPoolExecutor(4).map(one,[(i,V,i%E==0) for i in range(s,s+n)]))
    print('programs',n,'wrong',C(x[1] for x in X if x[1])); 
    for i,v in enumerate(V):
        print(os.path.basename(v),'right accepted',sum(not x[1] and x[2][i]=='ok' for x in X),'of',sum(not x[1] for x in X),'| WRONG ACCEPTED',[x[:2] for x in X if x[1] and x[2][i]=='ok'][:8],'| right refused',C(x[2][i] for x in X if not x[1] and x[2][i]!='ok').most_common(8))
        print('   wrong refused with',C((x[1],x[2][i]) for x in X if x[1]).most_common(8))
    if len(V)>1: print('LOST',[x[0] for x in X if x[2][1]=='ok' and x[2][0]!='ok'][:8],'gained',len(g:=[(x[0],x[2][1]) for x in X if x[2][1]!='ok' and x[2][0]=='ok']),g[:5],'other words',sum(x[2][0]!=x[2][1] and 'ok' not in x[2] for x in X))
    print('run',C(x[3] for x in X).most_common(4))
