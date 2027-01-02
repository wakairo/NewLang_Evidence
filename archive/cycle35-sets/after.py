#!/usr/bin/env python3
"""after.py SEED COUNT NEW OLD [MORE...]: what a definition knows of its own parameters after a call (#2596, stage 3).
h(p, q, mp, mq, l[, k]) gets pointers, Allocations and Domains that it knows nothing of, calls functions that only
follow pointers, and then ends nodes, closes a Domain, or reads again. go gives it nodes x, y, z that lead to each other
or not, in one Domain or two. A model runs go. Truth: an ended node is used, a Domain is closed over a live node, a node is ended
twice or under the wrong Domain or freed with another Allocation, something is never ended.
So a compiler that learns too much from a call (or too little, and forgets that a root stands there) accepts a wrong one."""
import collections,os,random,re,subprocess,sys,tempfile
from concurrent.futures import ThreadPoolExecutor
import follow as F
NEXT='Option<ptr<Node>>'
class S:
    def __init__(s): s.w=F.W(False); s.open={'d1','d2'}; s.mem=set(); s.bad=None
def make(seed):
    r=random.Random(f'after {seed}'); two=r.random()<.4; s=S(); w=s.w
    dom={'x':'d1','y':'d1','z':'d2' if two else 'd1'}
    link={n:r.choice([None,None,*[m for m in 'xyz' if m!=n]]) for n in 'xyz'}
    for n in 'xyz': w.n[n]={'a':ord(n)-119,'b':5,'next':link[n]}; w.dom[n]=dom[n]; w.live.add(n); s.mem.add(n)
    P,Q=r.choice(['xy','xy','yx','xz','zx','xx']); 
    # what h does: the names stand for what go gives
    same=r.random()<.8; dq=dom[P] if r.random()<.1 else dom[Q]; K=dq!=dom[P]       # a second Domain is given when q needs one
    val={'p':P,'q':Q}; B=[]; k=0; alive={'p','q'}
    def dd(v): return dom[P] if v=='p' or not K else dq
    def dn(v): return 'l' if v=='p' or not K else 'k'
    fail=[None]
    def run(f):
        if fail[0]: return
        try: f()
        except F.Stop: fail[0]=w.bad
    def bad(t):
        w.bad=w.bad or t; raise F.Stop
    steps=r.randint(1,4); closed=set()
    for _ in range(steps):
        q=r.random(); k+=1
        if q<.7:
            f=r.choice(F.ORDER); np,nv,g,_,m=F.F[f]; a=[r.choice('pq') for _ in range(np)]; d=dd(a[0]); v=[r.randrange(9)]*nv
            B.append(f'let v{k} = loan_read({dn(a[0])}) {{ |s| {f}({", ".join([*a,*[f"usize({x})" for x in v],"s"])}) }};'); run(lambda:m(w,d,*[val[x] for x in a],*v))
        elif q<.85 and alive:
            v=r.choice(sorted(alive)); alive.discard(v) if r.random()<.9 else None
            o=v if r.random()<.9 else 'q' if v=='p' else 'p'
            B.append(f'let e{k} = loan_exclusive_read({dn(v)}) {{ |t| destroy({v}, t) }}; deallocate(m{o}, erase_slot<Node>(e{k}));')
            def end(v=v,o=o):
                n=val[v]; w.use(n,dd(v)); w.live.discard(n); s.mem.discard(n)
                if val[o]!=n: bad('other Allocation')
            run(end)
        else:
            v=r.choice('pq'); g=r.choice(['get','far'])
            B.append(f'let l{k} = loan_read({dn(v)}) {{ |s| let r = ref_from_ptr(read, {v}, s); read(r@next) }}; let v{k} = match l{k} {{ None => {{ usize(0) }}, Some(g) => {{ loan_read({dn(v)}) {{ |s| {g}(g, s) }} }}, }};')
            def go(v=v,g=g):
                w.use(val[v],dd(v)); n=w.n[val[v]]['next']
                if n: F.F[g][4](w,dd(v),n)
            run(go)
    ends=[v for v in 'pq' if v in alive and r.random()<.93]; r.shuffle(ends)
    for v in ends:
        k+=1; B.append(f'let e{k} = loan_exclusive_read({dn(v)}) {{ |t| destroy({v}, t) }}; deallocate(m{v}, erase_slot<Node>(e{k}));')
        def end(v=v): w.use(val[v],dd(v)); w.live.discard(val[v]); s.mem.discard(val[v])
        run(end)
    left=[v for v in alive if v not in ends]
    # the third node is ended by go: before h, or after it (then the Domain under it must still be open)
    third=next(n for n in 'xyz' if n not in(P,Q)); others=[n for n in 'xyz' if n not in(P,Q)]; before=r.random()<.5
    close=['l']+(['k'] if K else []); back=[] 
    hold={dom[n] for n in others}   # Domains that go still needs when the others end later
    for c in list(close):
        D_=dom[P] if c=='l' else dq
        if not before and D_ in hold and r.random()<.85: close.remove(c); back.append((c,D_))
    for c in close:
        D_=dom[P] if c=='l' else dq
        def shut(D_=D_):
            if any(w.dom[n]==D_ for n in w.live): bad('a Domain closed over a live node')
            s.open.discard(D_)
        if before: B.append(f'finalize_domain({c});')
        else: B.append(f'finalize_domain({c});')
    R='unit' if not back else 'LifetimeDomain' if len(back)==1 else 'Two'
    ret='unit' if not back else back[0][0] if len(back)==1 else f'Two {{ a: {back[0][0]}, b: {back[1][0]} }}'
    return r,two,dom,link,P,Q,K,dq,B,R,ret,back,close,others,before,left,fail,w,s
def program(seed):
    """the same draws, put into order: others end before h (then the model must end them first)"""
    r,two,dom,link,P,Q,K,dq,B,R,ret,back,close,others,before,left,fail,w,s=make(seed)
    used=set(re.findall(r'\b(\w+)\(',' '.join(B)))&set(F.F)
    while True:
        more={g for f in used for g in re.findall(r'\b(\w+)\(',F.F[f][3]) if g in F.F}|used
        if more==used: break
        used=more
    end=lambda n,d:f'let f{n} = loan_exclusive_read({d}) {{ |t| destroy({n}, t) }}; deallocate(m{n}, erase_slot<Node>(f{n}));'
    dup=P==Q
    T=['let d1 = lifetime_domain(); let d2 = lifetime_domain();']
    for i,b in enumerate('xyz'):
        undo=' '.join(end(a,dom[a]).replace('let f','let u').replace('(f','(u') for a in 'xyz'[:i]); undo=re.sub(r'<Node>\(u','<Node>(u',undo)
        T.append(f'let g{b} = match try_allocate_one<Node>() {{ None => {{ {undo} finalize_domain(d1); finalize_domain(d2); return usize(999); }}, Some(g) => {{ g }}, }}; let OneBacking {{ allocation: m{b}, raw: w{b} }} = g{b}; let i{b} = into_slot<Node>(w{b}); let {b} = loan_read({dom[b]}) {{ |s| initialize(i{b}, Node {{ a: usize({ord(b)-119}), b: usize(5), next: {NEXT}::None }}, s) }};')
    for n in 'xyz':
        if link[n]: T.append(f'loan_read({dom[n]}) {{ |s| let w = ref_from_ptr(write, {n}, s); store(w@next, {NEXT}::Some({link[n]})) }};')
    return T,used,end
def every(seed):
    M=make(seed); r,two,dom,link,P,Q,K,dq,B,R,ret,back,close,others,before,left,fail,w,s=M
    if P==Q: return None       # one Allocation cannot be given twice
    T,used,end=program(seed); n=others[0]
    # the model again, in the order of the program
    if before: T.append(end(n,dom[n]))
    T.append(f'let h0 = h({P}, {Q}, m{P}, m{Q}, {dom[P]}'+(f', {dq}' if K else '')+');')
    left_open={'d1','d2'}-{dom[P]}-({dq} if K else set()); name={d:d for d in left_open}
    if len(back)==1: name[back[0][1]]='h0'
    elif len(back)==2: T.append('let Two { a: ha, b: hb } = h0;'); name[back[0][1]]='ha'; name[back[1][1]]='hb'
    if not before: T.append(end(n,name.get(dom[n],dom[n])))
    for d in name.values(): T.append(f'finalize_domain({d});')
    T.append('usize(1)')
    t='struct Node { a: usize, b: usize, next: Option<ptr<Node>> }\nstruct Two { a: LifetimeDomain, b: LifetimeDomain }\n'+'\n'.join(F.text(f) for f in F.ORDER if f in used)
    t+=f'\nfn h(p: ptr<Node>, q: ptr<Node>, mp: Allocation, mq: Allocation, l: LifetimeDomain'+(', k: LifetimeDomain' if K else '')+f') -> {R} {{\n  '+'\n  '.join([*B,ret])+'\n}\nexport(c) fn go() -> usize {\n  '+'\n  '.join(T)+'\n}\n'
    return t
MAIN='#include <stdio.h>\n#include "l.h"\nint main(void){printf("%zu\\n",go());return 0;}\n'
def one(a):
    seed,V=a; t=every(seed)
    if t is None: return None
    with tempfile.TemporaryDirectory() as d:
        open(d+'/a.nl','w').write(t); o=[F.ask(v,d+'/a.nl') for v in V]; ran=''
        if o[0]=='ok' and (seed%4==0 or o[1]!='ok'):       # truth by running: ASan and the leak check see an ended node, a wrong Allocation and a lost node
            q=subprocess.run([V[0],'--emit-c-library','l','a.nl'],cwd=d,capture_output=True,text=True); open(d+'/m.c','w').write(MAIN)
            q=q if q.returncode else subprocess.run('gcc -std=gnu17 -w -fsanitize=address,undefined -fno-sanitize-recover=all -I. m.c l*.c -o m && ./m',shell=True,cwd=d,capture_output=True,text=True)
            ran='ran' if q.returncode==0 and q.stdout=='1\n' else 'BAD RUN '+q.stderr[:200]
    return seed,o,ran
if __name__=='__main__':
    if sys.argv[1]=='show': print(every(int(sys.argv[2]))); sys.exit()
    s,n=map(int,sys.argv[1:3]); V=[os.path.abspath(x) for x in sys.argv[3:]]; C=collections.Counter
    X=[x for x in ThreadPoolExecutor(4).map(one,[(i,V) for i in range(s,s+n)]) if x]; print('programs',len(X))
    for i,v in enumerate(V):
        print(os.path.basename(v),C(x[1][i] for x in X).most_common(9))
        if i!=1: print('   accepted, and the base refuses',len(g:=[(x[0],x[1][1]) for x in X if x[1][i]=='ok' and x[1][1]!='ok']),C(y for _,y in g),g[:6],'| refused, and the base accepts',sum(x[1][i]!='ok' and x[1][1]=='ok' for x in X))
    print('run',C(x[2] for x in X).most_common(4))
