"""fields.py COMPILER: one owner, each way in which it is taken on, and one field changed at a time (#2687)."""
import subprocess,sys,tempfile,os
from concurrent.futures import ThreadPoolExecutor
CC=sys.argv[1]; SHOW=sys.argv[2:]
HEAD='''struct N { v: u8, n: Option<ptr<N>> }
struct T { y: ptr<N>, a: Allocation, d: LifetimeDomain, c: u8 }
sum M { Got(T), No }
fn done(o: T) -> unit { let T { y, a, d, c } = o; let e = loan_exclusive_read(d) { |x| destroy(y, x) }; let w = erase_slot<N>(e); deallocate(a, w); finalize_domain(d) }
'''
def fresh(V,C,L,ok,no,n):
    return f'''match try_allocate_one<N>() {{ None => {{ {no} }}, Some(g{n}) => {{ let OneBacking {{ allocation: a{n}, raw: w{n} }} = g{n}; let d{n} = lifetime_domain(); let p{n} = into_slot<N>(w{n});
 let y{n} = loan_read(d{n}) {{ |s| initialize(p{n}, N {{ v: u8({V}), n: {L} }}, s) }}; let m{n} = T {{ y: y{n}, a: a{n}, d: d{n}, c: u8({C}) }}; {ok} }}, }}'''
# the other edge: (text that ends with an owner, or with LEAVE)
def other(V,C,L,leave,end='done(o)',pre=''):
    if pre: return fresh(5,5,NONE,fresh(V,C,'Option<ptr<N>>::Some(old8)',f'done(k6); {end}; {leave("m9")}',f'done(k6); {leave("o")}',9).replace('match','let T { y: old8, a: a8x, d: d8x, c: c8x } = m6; let k6 = T { y: old8, a: a8x, d: d8x, c: c8x }; match',1),leave('o'),6)
    return fresh(V,C,L,f'{end}; {leave("m9")}',leave('o'),9)
X=lambda e:e
import re
oo=lambda t,n='oo':re.sub(r'\bo\b(?!:)',n,t)
def ways(V,C,L,end='done(o)',pre='',mix=None):
    got=(lambda l:lambda e:l(e if e=='o' or not mix else mix))
    A=other(V,C,L,got(X),end,pre); CO=lambda e:f'continue({e}, i + usize(1));'; BR=lambda e:f'break {e};'; RT=lambda e:f'return {e};'
    sig='o: T, c: bool, q: ptr<N>'
    yield 'if','',f'if (c) {{ {A} }} else {{ o }}'
    yield 'match','',f'match (if (c) {{ Option<u8>::None }} else {{ Option<u8>::Some(u8(1)) }}) {{ None => {{ {A} }}, Some(u) => {{ o }}, }}'.replace('match (if (c) { Option<u8>::None } else { Option<u8>::Some(u8(1)) })','match tag')
    yield 'break','',f'loop (i = usize(0)) {{ if (i < usize(3)) {{ if (c) {{ {other(V,C,L,got(BR),end,pre)} }} else {{ continue(i + usize(1)); }} }} else {{ break o; }} }}'
    yield 'continue','',f'loop (oo = o, i = usize(0)) {{ if (i < usize(3)) {{ if (c) {{ {oo(other(V,C,L,got(CO),end,pre))} }} else {{ continue(oo, i + usize(1)); }} }} else {{ break oo; }} }}'
    yield 'tail fn',f'fn way({sig}) -> T {{ if (c) {{ {A} }} else {{ o }} }}\n','way(o, c, q)'
    yield 'return fn',f'fn way({sig}) -> T {{ if (c) {{ {other(V,C,L,got(RT),end,pre)} }} else {{ unit }}; o }}\n','way(o, c, q)'
    yield 'loop fn',f'fn way({sig}) -> T {{ loop (oo = o, i = usize(0)) {{ if (i < usize(3)) {{ if (c) {{ {oo(other(V,C,L,got(CO),end,pre))} }} else {{ continue(oo, i + usize(1)); }} }} else {{ break oo; }} }} }}\n','way(o, c, q)'
    SM=lambda e:f'M::Got({e})'
    yield 'sum if','','match sm { No => { m0 }, Got(z) => { z }, }'.replace('{ m0 }','{ return u8(0); }'),f'let sm = if (c) {{ {other(V,C,L,got(SM),end,pre)} }} else {{ M::Got(o) }};'
NONE='Option<ptr<N>>::None'; LINK='Option<ptr<N>>::Some(q)'
READ='let T {{ y: y7, a: a7, d: d7, c: c7 }} = t; {0} let r7 = loan_read(d7) {{ |s| {1} }}; done(T {{ y: y7, a: a7, d: d7, c: c7 }}); '
def use(body,pre=''): return READ.format(pre,body)
VAL='let b = { let j = ref_from_ptr(read, y7, s); read(j@v) }; '
LINKR=' let j = ref_from_ptr(read, y7, s); match read(j@n) { None => { u8(0) }, Some(x) => { let k = ref_from_ptr(read, x, dq); read(k@v) }, } '
CASES=[ # name, expected, kwargs, use
 ('contents right',1,dict(V=7,C=5),use(VAL+'b - u8(5)')),
 ('contents wrong',0,dict(V=0,C=5),use(VAL+'b - u8(5)')),
 ('member right',1,dict(V=5,C=7),use('c7 - u8(5)')),
 ('member wrong',0,dict(V=5,C=0),use('c7 - u8(5)')),
 ('root new ptr',1,dict(V=5,C=5),use(VAL+'b')),
 ('root old ptr',0,dict(V=5,C=5),use('let j = ref_from_ptr(read, old, s); read(j@v)')),
 ('alloc right',1,dict(V=5,C=5,end='let T { y: y3, a: a3, d: d3, c: c3 } = o; done(T { y: y3, a: a3, d: d3, c: c3 })'),use('u8(1)')),
 ('ends none',0,dict(V=5,C=5,end='unit'),use('u8(1)')),
 ('ends twice',0,dict(V=5,C=5,end='done(o); done(o)'),use('u8(1)')),
 ('result kept',0,dict(V=5,C=5),'let r7 = u8(1); '),
 ('result twice',0,dict(V=5,C=5),'done(t); done(t); let r7 = u8(1); '),
 ('allocs swapped',0,dict(V=5,C=5,end='let T { y: y3, a: a3, d: d3, c: c3 } = o; let T { y: y4, a: a4, d: d4, c: c4 } = m9; done(T { y: y3, a: a4, d: d3, c: c3 })',mix='T { y: y4, a: a3, d: d4, c: c4 }'),use('u8(1)')),
 ('domains swapped',0,dict(V=5,C=5,end='let T { y: y3, a: a3, d: d3, c: c3 } = o; let T { y: y4, a: a4, d: d4, c: c4 } = m9; done(T { y: y3, a: a3, d: d4, c: c3 })',mix='T { y: y4, a: a4, d: d3, c: c4 }'),use('u8(1)')),
 ('ptrs swapped',0,dict(V=5,C=5,end='let T { y: y3, a: a3, d: d3, c: c3 } = o; let T { y: y4, a: a4, d: d4, c: c4 } = m9; done(T { y: y4, a: a3, d: d3, c: c3 })',mix='T { y: y3, a: a4, d: d4, c: c4 }'),use('u8(1)')),
 ('taken apart',1,dict(V=5,C=5,end='let T { y: y3, a: a3, d: d3, c: c3 } = o; let T { y: y4, a: a4, d: d4, c: c4 } = m9; done(T { y: y3, a: a3, d: d3, c: c3 })',mix='T { y: y4, a: a4, d: d4, c: c4 }'),use('u8(1)')),
 ('loan over',0,dict(V=5,C=5),'LOAN'),
 ('link right',1,dict(V=5,C=5,L=LINK),use(LINKR)),
 ('link dead',0,dict(V=5,C=5,pre='K'),use(LINKR)),
 ('link dead unread',1,dict(V=5,C=5,pre='K'),use('u8(1)')),
]
GO='''fn go(c: bool, tag: Option<u8>) -> u8 { let dq = lifetime_domain(); match try_allocate_one<N>() { None => { finalize_domain(dq); u8(0) }, Some(gq) => { let OneBacking { allocation: aq, raw: wq } = gq; let pq = into_slot<N>(wq);
 let q = loan_read(dq) { |s| initialize(pq, N { v: u8(9), n: Option<ptr<N>>::None }, s) }; let r = inner(c, tag, dq, q); let eq = loan_exclusive_read(dq) { |x| destroy(q, x) }; deallocate(aq, erase_slot<N>(eq)); finalize_domain(dq); r }, } }
fn main() -> unit { let a = go(true, Option<u8>::None); let b = go(false, Option<u8>::Some(u8(1))); unit }
'''
def build():
    for name,good,kw,u in CASES:
        kw=dict(kw); L=kw.pop('L',NONE); L0=LINK if 'link' in name else NONE
        for w in ways(kw.pop('V'),kw.pop('C'),L,**kw):
            n,fns,e=w[:3]; before=w[3] if len(w)>3 else ''
            if u=='LOAN': body=f'let T {{ y: y5, a: a5, d: d5, c: c5 }} = o; let r7 = loan_read(d5) {{ |s| let r5 = ref_from_ptr(read, y5, s); let o5 = T {{ y: y5, a: a5, d: d5, c: c5 }}; {oo(before,"o5")} let t = {oo(e,"o5")}; done(t); read(r5@v) }};'
            else: body=f'{before} let t = {e}; {u}'
            text=HEAD+fns+f'fn inner(c: bool, tag: Option<u8>, dq: LifetimeDomain, q: ptr<N>) -> u8 {{ '+fresh(5,5,L0,f'let T {{ y: old, a: a0, d: d0, c: c0 }} = m1; let o = T {{ y: old, a: a0, d: d0, c: c0 }}; {body} r7','u8(0)',1)+' }\n'+GO
            text=text.replace('dq: LifetimeDomain','dq: ref<read, LifetimeDomain>').replace('inner(c, tag, dq, q)','loan_read(dq) { |h| inner(c, tag, h, q) }')
            yield name,n,good,text
def run(j):
    name,n,good,text=j
    with tempfile.NamedTemporaryFile('w',suffix='.nl',delete=False) as f: f.write(text)
    r=subprocess.run([CC,'--check',f.name],capture_output=True,text=True)
    c=subprocess.run([CC,f.name],capture_output=True,text=True) if r.returncode==0 else r
    os.unlink(f.name); import re
    m=re.search(r'\[([A-Z0-9-]+)\]',r.stderr)
    return name,n,good,('ok' if c.returncode==0 else 'NO C') if r.returncode==0 else m.group(1) if m else r.stderr[:60],text,r.stderr
with ThreadPoolExecutor(4) as p: R=list(p.map(run,build()))
W=[]; [W.append(r[1]) for r in R if r[1] not in W]
for name,good,_,_ in CASES:
    row=[r for r in R if r[0]==name]
    if row: print(('pass  ' if good else 'refuse'),f'{name:16}',' | '.join(f'{r[1]}: {r[3]}' for r in row))
for s in SHOW:
    a,b=s.split(':')
    for r in R:
        if r[0]==a and r[1]==b: print(r[4]); print(r[5][:900])
