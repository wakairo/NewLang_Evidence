#!/usr/bin/env python3
"""looplink.py NEW [OLD..] [--random SEED COUNT] [--run N] [--keep] -- a loop that changes links, and what is known after it (order 3 of cycle 36: the links at the end of a round may be SOME of those assumed at the start of it).
Three nodes; a round sets, clears, follows or hands on links, here or in a function, always, one way of c, or in the first round only. After the loop, or within it, a link is followed: the number found there is an index, or the node is used after one of the nodes has ended.
Right and wrong are found by running a small model for n = 0..5 and both c: wrong means that one of these runs breaks. Accepted right programs (200 of them) are run under ASan, and the values are compared."""
import collections,os,random,re,subprocess,sys,tempfile
from concurrent.futures import ThreadPoolExecutor
a=sys.argv[1:]; seed,count=(int(a[a.index('--random')+1]),int(a[a.index('--random')+2])) if '--random' in a else (1,3000)
if '--random' in a: i=a.index('--random'); del a[i:i+3]
nrun=200
if '--run' in a: i=a.index('--run'); nrun=int(a[i+1]); del a[i:i+2]
keep='--keep' in a; CS=[x for x in a if x!='--keep']; R=random.Random(seed); K={'x':2,'z':5,'y':3}
T='Option<ptr<N>>'
F=f'''struct N {{ k: u8, next: {T} }}
fn set(a: ptr<N>, b: ptr<N>, d: ref<read,LifetimeDomain>) -> unit {{ let w = ref_from_ptr(write, a, d); store(w@next, {T}::Some(b)) }}
fn clear(a: ptr<N>, d: ref<read,LifetimeDomain>) -> unit {{ let w = ref_from_ptr(write, a, d); store(w@next, {T}::None) }}
fn same(a: ptr<N>, b: ptr<N>, d: ref<read,LifetimeDomain>) -> unit {{ let r = ref_from_ptr(read, b, d); let o = read(r@next); let w = ref_from_ptr(write, a, d); store(w@next, o) }}
fn skip(a: ptr<N>, d: ref<read,LifetimeDomain>) -> unit {{ let r = ref_from_ptr(read, a, d); let o = read(r@next); match o {{ None => {{ unit }}, Some(t) => {{ let q = ref_from_ptr(read, t, d); let p = read(q@next); let w = ref_from_ptr(write, a, d); store(w@next, p) }}, }} }}
fn put(a: ptr<N>, d: ref<read,LifetimeDomain>) -> unit {{ let r = ref_from_ptr(read, a, d); let o = read(r@next); match o {{ None => {{ unit }}, Some(t) => {{ let w = ref_from_ptr(write, t, d); store(w@k, u8(7)) }}, }} }}
fn maybe(a: ptr<N>, b: ptr<N>, c: bool, d: ref<read,LifetimeDomain>) -> unit {{ if (c) {{ return unit; }} else {{ unit }}; let w = ref_from_ptr(write, a, d); store(w@next, {T}::Some(b)) }}
'''
def body(fn):                                       # the text of a function, to be written here
    m=re.search(rf'fn {fn}\((.*?)\) -> unit {{ (.*) }}\n',F); return m[2]
def op(o,here):
    f,*xs=o
    if not here or f=='maybe': return f'{f}({", ".join(xs)}{", c" if f=="maybe" else ""}, d)'
    b=body(f); return '{ '+''.join(f'let {p} = {x}; ' for p,x in zip('ab',xs))+b+' }'
def do(s,o,c):
    k,n=s; f,a,*b=o
    if f=='set': n[a]=b[0]
    elif f=='clear': n[a]=None
    elif f=='same': n[a]=n[b[0]]
    elif f=='skip':
        if n[a]: n[a]=n[n[a]]
    elif f=='put':
        if n[a]: k[n[a]]=7
    elif f=='maybe':
        if not c: n[a]=b[0]
def make():
    links={m:R.choice([None]+[x for x in 'xzy'[:i]]) for i,m in enumerate('xzy')}
    def o(): f=R.choice(['set','set','set','clear','same','skip','put','maybe']); return (f,R.choice('yyyzx'))+((R.choice('xzy'),) if f in('set','same','maybe') else ())
    ops=[(o(),R.choice(['always','always','c','not c','first']),R.random()<.5) for _ in range(R.choice([1,1,2,2,3]))]
    before=[(o(),'always',R.random()<.5)] if R.random()<.3 else []
    ask=R.choice(['after','after','inside','ended','none']); who=R.choice('yyz'); end=R.choice([m for m in 'xzy' if m!=who]); lim=R.choice([3,4,6,6,8]); two=R.random()<.15
    wrong=False; vals=[]
    for n in range(6):
        for c in(0,1):
            s=(dict(K),dict(links))
            for q,_,_ in before: do(s,q,c)
            look=lambda: s[0][s[1][who]] if s[1][who] else 0
            for i in range(n):
                if ask=='inside' and look()>=lim: wrong=True
                for _ in range(2 if two else 1):
                    for q,w,_ in ops:
                        if w=='always' or w=='c' and c or w=='not c' and not c or w=='first' and i==0: do(s,q,c)
            if ask=='after' and look()>=lim: wrong=True
            if ask=='ended' and s[1][who]==end: wrong=True
            vals.append(look() if ask in('after','ended') else 1)
    look=f'{{ let r_ = ref_from_ptr(read, {who}, d); match read(r_@next) {{ None => {{ u8(0) }}, Some(t_) => {{ let q_ = ref_from_ptr(read, t_, d); read(q_@k) }}, }} }}'
    tab=lambda e:f'{{ let t_ = Array<u8,{lim}>{{{", ".join(["u8(1)"]*lim)}}}; let h_ = loan_read(t_) {{ |q| read(element(array_span(q), usize({e}))) }}; unit }}'
    G={'always':'%s; ','c':'if (c) { %s } else { unit }; ','not c':'if (c) { unit } else { %s }; ','first':'if (i == u8(0)) { %s } else { unit }; '}
    st=lambda L:''.join(G[w]%op(q,h) for q,w,h in L)
    rnd=st(ops)
    if two: rnd='loop (j = u8(0)) { if (j < u8(2)) { '+rnd+'continue(j + u8(1)); } else { break unit; } }; '
    if ask=='inside': rnd=f'let v_ = {look}; {tab('v_')}; '+rnd
    main=st(before)+f'loop (i = u8(0)) {{ if (i < n) {{ {rnd}continue(i + u8(1)); }} else {{ break unit; }} }}; '
    main+=f'let v = {look}; {tab('v')}; v' if ask=='after' else 'u8(1)'
    t=''
    for i,n in enumerate('xzy'):
        t+=f'let g{n} = match try_allocate_one<N>() {{ None => {{ '+''.join(f'let e_{m} = loan_exclusive_read(dd) {{ |t| destroy({m}, t) }}; deallocate(m{m}, erase_slot<N>(e_{m})); ' for m in 'xzy'[:i])+f'finalize_domain(dd); return u8(99); }}, Some(g) => {{ g }}, }}; let OneBacking {{ allocation: m{n}, raw: r{n} }} = g{n}; let i{n} = into_slot<N>(r{n}); let {n} = loan_read(dd) {{ |s| initialize(i{n}, N {{ k: u8({K[n]}), next: {T}::'+(f'Some({links[n]})' if links[n] else 'None')+' }, s) }; '
    E=lambda m:f'let e_{m} = loan_exclusive_read(dd) {{ |t| destroy({m}, t) }}; deallocate(m{m}, erase_slot<N>(e_{m})); '
    tail=(E(end)+f'let v9 = loan_read(dd) {{ |d| {look} }}; '+''.join(E(m) for m in 'xzy' if m!=end)+'finalize_domain(dd); v9') if ask=='ended' else ''.join(map(E,'xzy'))+'finalize_domain(dd); v'
    return F+f'export(c) fn go(n: u8, c: bool) -> u8 {{ if (n > u8(5)) {{ return u8(98); }} else {{ unit }}; let dd = lifetime_domain(); {t}let v = loan_read(dd) {{ |d| {main} }}; {tail} }}\n',wrong,vals,ask
W=tempfile.mkdtemp(prefix='looplink-'); P=[make() for _ in range(count)]
for i,p in enumerate(P): open(f'{W}/{i}.nl','w').write(p[0])
def ck(j):
    c,i=j; q=subprocess.run([c,'--check',f'{W}/{i}.nl'],capture_output=True,text=True); return 'accepted' if not q.returncode else (re.findall(r'\[([A-Z0-9-]+)',q.stderr) or [str(q.returncode)])[0]
def run(i):
    d=f'{W}/r{i}'; os.mkdir(d); q=subprocess.run([CS[0],'--emit-c-library','q',f'{W}/{i}.nl'],cwd=d,capture_output=True,text=True)
    if q.returncode: return 'no C',i
    open(d+'/m.c','w').write('#include "q.h"\n#include <stdio.h>\nint main(void){for(int n=0;n<6;n++)for(int c=0;c<2;c++)printf("%d ",(int)go(n,c));}\n')
    g=subprocess.run('gcc -g -fsanitize=address,undefined m.c q.c -o m && ./m',shell=True,cwd=d,capture_output=True,text=True)
    return ('ran' if not g.returncode and list(map(int,g.stdout.split()))==P[i][2] else 'DIFFERS '+g.stderr[:200]),i
print('programs',count,'right',sum(not p[1] for p in P),dict(collections.Counter((p[3],'wrong' if p[1] else 'right') for p in P)))
A={}
with ThreadPoolExecutor(3) as E:
    for c in CS:
        A[c]=r=list(E.map(ck,[(c,i) for i in range(count)])); n=os.path.basename(c); bad=[i for i,p in enumerate(P) if p[1] and r[i]=='accepted']
        for w,g in((False,'right'),(True,'wrong')): print(n,g,dict(collections.Counter(r[i] for i,p in enumerate(P) if p[1]==w).most_common()))
        print(n,'WRONG ACCEPTED',len(bad),bad[:8])
        if c!=CS[0]: l=[i for i,p in enumerate(P) if not p[1] and r[i]=='accepted'!=A[CS[0]][i]]; print('  LOST against it',len(l),l[:8],'gained',sum(not p[1] and r[i]!='accepted'==A[CS[0]][i] for i,p in enumerate(P)))
    ok=[i for i,p in enumerate(P) if not p[1] and A[CS[0]][i]=='accepted']; ok.sort(key=lambda i:len(CS)>1 and A[CS[1]][i]=='accepted'); q=list(E.map(run,ok[:nrun])); print('run',dict(collections.Counter(x[0] for x in q)),[x for x in q if x[0]!='ran'][:4])
if keep: print(W)
else: subprocess.run(['rm','-rf',W])
