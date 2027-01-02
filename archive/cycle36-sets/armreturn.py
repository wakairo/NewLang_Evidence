#!/usr/bin/env python3
"""armreturn.py NEWLANGC... [--every N] [--keep] -- a function that returns early out of an arm, and what its caller then believes (#2710, a wrong acceptance of main that no differential judgement saw).
Right and wrong are known from the program alone, never from an older compiler: the early way leaves 9 where the normal one leaves 2, and the caller looks up a table of 4. Programs that every version gets wrong are printed for each version.
The arm is of: a sum with one owner or none, a sum with two owners, three variants, a copied Option, an allocation, an `if`, a loop, and an owner sum within an if, a loop or another match. What the early way leaves: the result, a number behind a ptr, a link, the field of a ref<write>."""
import collections,itertools,os,re,subprocess,sys,tempfile
from concurrent.futures import ThreadPoolExecutor
a=sys.argv[1:]; every=1
if '--every' in a: i=a.index('--every'); every=int(a[i+1]); del a[i:i+2]
keep='--keep' in a; CS=[x for x in a if x!='--keep']
L='Option<ptr<Node>>'
H=f'struct Node {{ a: usize, next: {L} }}\nstruct Hold {{ at: ptr<Node>, mem: Allocation, life: LifetimeDomain }}\nsum Maybe {{ No, Got(Hold) }}\nsum Two {{ One(Hold), Other(Hold) }}\nsum Three {{ Zero, Left(Hold), Right(Hold) }}\n'
OPEN=lambda h,i:f'let Hold {{ at: p{i}, mem: m{i}, life: l{i} }} = {h}; '
END=lambda i:f'let e{i} = loan_exclusive_read(l{i}) {{ |k| destroy(p{i}, k) }}; finalize_domain(l{i}); deallocate(m{i}, erase_slot<Node>(e{i})); '
H+='fn end(h: Hold) -> unit { '+OPEN('h',0)+END(0)+'unit }\n'
H+=f'fn make(v: usize) -> Maybe {{ match try_allocate_one<Node>() {{ None => {{ Maybe::No }}, Some(g) => {{ let OneBacking {{ allocation, raw }} = g; let m = allocation; let e = into_slot<Node>(raw); let d = lifetime_domain(); let p = loan_read(d) {{ |s| initialize(e, Node {{ a: v, next: {L}::None }}, s) }}; Maybe::Got(Hold {{ at: p, mem: m, life: d }}) }}, }} }}\n'
TAB='let t_ = Array<u8,4>{u8(1), u8(1), u8(1), u8(1)}; let o_ = loan_read(t_) { |q_| read(element(array_span(q_), v_)) }; '
SIG='q: ptr<Node>, z: ptr<Node>, w: ref<write,usize>, s: ref<read,LifetimeDomain>'
ARG='p2, p3, w, s'
# what the early way does, with its result; what the caller looks at
def early(eff,v):
    return {'result':'','number':f'{{ let r_ = ref_from_ptr(write, q, s); store(r_@a, usize({v})) }}; ',
            'link':f'{{ let r_ = ref_from_ptr(write, q, s); store(r_@next, {L}::Some(z)) }}; ','ref':f'store(w, usize({v})); '}[eff]+f'return usize({v if eff=="result" else 2}); '
SEE={'result':'let v_ = k_; ','number':'let v_ = { let r_ = ref_from_ptr(read, p2, s); read(r_@a) }; ','ref':'let v_ = read(w); ',
     'link':'let v_ = { let r_ = ref_from_ptr(read, p2, s); match read(r_@next) { None => { usize(0) }, Some(t) => { let u_ = ref_from_ptr(read, t, s); read(u_@a) }, } }; '}
# a third node under the same Domain, holding v: the link leads there
THIRD=lambda v:f'let g3 = match try_allocate_one<Node>() {{ None => {{ end(x); {END(2)}return usize(97); }}, Some(g) => {{ g }}, }}; let OneBacking {{ allocation: m3, raw: w3 }} = g3; let s3 = into_slot<Node>(w3); let p3 = loan_read(l2) {{ |s| initialize(s3, Node {{ a: usize({v}), next: {L}::None }}, s) }}; '
END3='let e3 = loan_exclusive_read(l2) { |k| destroy(p3, k) }; deallocate(m3, erase_slot<Node>(e3)); '
KINDS={ # parameter, its arms: (pattern, what has to be ended)
'one owner or none':('h: Maybe',[('No',''),('Got(x)','end(x); ')]),'two owners':('h: Two',[('One(x)','end(x); '),('Other(x)','end(x); ')]),
'three':('h: Three',[('Zero',''),('Left(x)','end(x); '),('Right(x)','end(x); ')]),'copied':('h: Option<u8>',[('None',''),('Some(x)','')]),
'allocation':('',[('None',''),('Some(g)','let OneBacking { allocation, raw } = g; deallocate(allocation, raw); ')]),'made by a function':('',[('No',''),('Got(x)','end(x); ')]),'if':('h: bool',None),'loop':('n: u8',None)}
WHAT={'allocation':'try_allocate_one<Node>()','made by a function':'make(usize(1))'}
def callee(kind,pos,eff,v,nest,sure):
    E=early(eff,v); par,arms=KINDS[kind]
    def arm(i,e):
        if i not in pos: return e+'usize(2)'
        if sure and (i==pos[0] or sure=='all'): return e+E
        return (e+f'if (c == u8(0)) {{ {E}}} else {{ unit }}; usize(2)') if i%2 else f'if (c == u8(0)) {{ {e}{E}}} else {{ unit }}; {e}usize(2)'
    if kind=='if': b=f'if (h) {{ {arm(0,"")} }} else {{ {arm(1,"")} }}'
    elif kind=='loop': b=f'loop (i = u8(0)) {{ if (i < n) {{ if (c == i) {{ {E}}} else {{ unit }}; continue(i + u8(1)); }} else {{ break usize(2); }} }}'
    else: b=f'match {WHAT.get(kind,"h")} {{ '+' '.join(f'{p} => {{ {arm(i,e)} }},' for i,(p,e) in enumerate(arms))+' }'
    if nest=='in an if': b=f'if (c < u8(200)) {{ {b} }} else {{ '+('match h { '+' '.join(f'{p} => {{ {e}usize(2) }},' for p,e in arms)+' }' if 'sum' not in kind and arms and par and kind!='copied' else 'usize(2)')+' }'
    if nest=='let, then more': b=f'let k_ = {b}; let j_ = if (c == u8(7)) {{ usize(1) }} else {{ k_ }}; j_'
    return f'fn f({par+", " if par else ""}c: u8, {SIG}) -> usize {{ {b} }}\n'
def caller(kind,how,eff,v):
    mk={'one owner or none':['end(x); Maybe::No','Maybe::Got(x)'],'two owners':['Two::One(x)','Two::Other(x)'],'three':['end(x); Three::Zero','Three::Left(x)','Three::Right(x)'],'copied':['end(x); Option<u8>::None','end(x); Option<u8>::Some(u8(1))'],'if':['end(x); true','end(x); false']}.get(kind)
    pre='end(x); '; a=''
    if mk:
        if how[0]=='known': pre=f'let m = {{ {mk[how[1]]} }}; '
        else:
            t=mk[-1]
            for j,y in list(enumerate(mk))[-2::-1]: t=f'if (b == u8({j})) {{ {y} }} else {{ {t} }}'
            pre=f'let m = {t}; '
        a='m, '
    elif kind=='loop': a='b, '
    call=f'let k_ = f({a}c, {ARG}); '
    extra=''
    if how[0]=='wrapped': extra=f'fn g({(KINDS[kind][0]+", ") if KINDS[kind][0] else ""}c: u8, {SIG}) -> usize {{ let r = f({KINDS[kind][0].split(":")[0]+", " if KINDS[kind][0] else ""}c, q, z, w, s); r }}\n'; call=call.replace('= f(','= g(')
    return extra+('export(c) fn go(b: u8, c: u8) -> usize { match make(usize(2)) { No => { usize(99) }, Got(x) => { match make(usize(2)) { No => { end(x); usize(98) }, Got(y) => { '
      +OPEN('y',2)+(f'let p3 = p2; ' if eff!='link' else THIRD(v))+f'let r0 = {{ {pre}let n_ = usize(2); loan_write(n_) {{ |w| loan_read(l2) {{ |s| '+call+SEE[eff]+TAB+'usize(o_) } } }; '+(END3 if eff=='link' else '')+END(2)+'r0 }, } }, } }\n')
def programs():
    for kind,(par,arms) in KINDS.items():
        n=len(arms) if arms else 2
        for pos in ([(0,)] if kind=='loop' else [(i,) for i in range(n)]+[tuple(range(n))]):
            for eff,v,nest,sure in itertools.product(SEE,(9,1),('plain','let, then more','in an if'),(False,True,'all')):
                if kind=='loop' and (sure or nest!='plain') or sure=='all' and len(pos)<2: continue
                hows=[('unknown',),('wrapped',)]+([('known',i) for i in range(n)] if kind not in('loop','allocation','made by a function') else [])
                for how in hows:
                    ok=v==1 or how[0]=='known' and how[1] not in pos
                    yield f'{kind}/{pos}/{eff}/{v}/{nest}/{"all sure" if sure=="all" else "sure" if sure else "if c"}/{" ".join(map(str,how))}',H+callee(kind,pos,eff,v,nest,sure)+caller(kind,how,eff,v),ok
P=list(programs())[::every]
if __name__=='__main__':
    W=tempfile.mkdtemp(prefix='armreturn-')
    for i,(n,t,ok) in enumerate(P): open(f'{W}/{i}.nl','w').write(t)
    def ck(j):
        q=subprocess.run([j[0],'--check',f'{W}/{j[1]}.nl'],capture_output=True,text=True); return 'accepted' if not q.returncode else (re.findall(r'\[([A-Z0-9-]+)',q.stderr) or [str(q.returncode)])[0]
    print('programs',len(P),'right',sum(p[2] for p in P))
    with ThreadPoolExecutor(3) as E:
        A={c:list(E.map(ck,[(c,i) for i in range(len(P))])) for c in CS}
    for c,r in A.items():
        n=os.path.basename(c); bad=[i for i,p in enumerate(P) if not p[2] and r[i]=='accepted']
        for w,g in((True,'right'),(False,'wrong')): print(n,g,dict(collections.Counter(r[i] for i,p in enumerate(P) if p[2]==w).most_common()))
        print('  right accepted by kind',dict(collections.Counter(P[i][0].split('/')[0] for i in range(len(P)) if P[i][2] and r[i]=='accepted')))
        print(n,'WRONG ACCEPTED',len(bad),dict(collections.Counter(P[i][0].split('/')[0] for i in bad)),[P[i][0] for i in bad[:3]])
        if c!=CS[0]: l=[i for i,p in enumerate(P) if p[2] and r[i]=='accepted'!=A[CS[0]][i]]; print('  LOST against it',len(l),[P[i][0] for i in l[:4]])
    print(W) if keep else subprocess.run(['rm','-rf',W])
