"""pairs.py COMPILER [NAME]: facts that tie an owner to something beside it, at a loop parameter, an if, a break (#2687)."""
import subprocess,sys,tempfile,os,re
CC=sys.argv[1]
HEAD='''struct N { v: u8, k: u8 }
struct T { y: ptr<N>, a: Allocation, d: LifetimeDomain }
struct S { y: ptr<N>, a: Allocation }
sum M { Got(T), No }
fn done(o: T) -> unit { let T { y, a, d } = o; let e = loan_exclusive_read(d) { |x| destroy(y, x) }; let w = erase_slot<N>(e); deallocate(a, w); finalize_domain(d) }
fn close(m: M) -> unit { match m { Got(o) => { done(o) }, No => { unit }, } }
'''
def new(n,v,body,no,d=None):
    t=f'd{n}' if d is None else d
    mk=(f'let d{n} = lifetime_domain(); ' if d is None else '')
    ow=f'T {{ y: y{n}, a: a{n}, d: d{n} }}' if d is None else f'S {{ y: y{n}, a: a{n} }}'
    return f'match try_allocate_one<N>() {{ None => {{ {no} }}, Some(g{n}) => {{ let OneBacking {{ allocation: a{n}, raw: w{n} }} = g{n}; {mk}let p{n} = into_slot<N>(w{n}); let y{n} = loan_read({t}) {{ |s| initialize(p{n}, N {{ v: u8({v}), k: u8({v}) }}, s) }}; let o{n} = {ow}; {body} }}, }}'
IN='fn go(c: bool, n: usize) -> u8 { %s }\nfn main() -> unit { let a = go(true, usize(3)); let b = go(false, usize(0)); unit }\n'
def see(o,d,v='b'): return f'let T {{ y: {d}y, a: {d}a, d: {d}d }} = {o}; let {d}r = loan_read({d}d) {{ |s| let j = ref_from_ptr(read, {d}y, s); let b = read(j@v); {v} }}; done(T {{ y: {d}y, a: {d}a, d: {d}d }});'
P=[]
def two(v1,v2,body): return IN%new(1,v1,new(2,v2,body,'done(o1); u8(0)'),'u8(0)')
L2=lambda cont,use:f'loop (x = o1, z = o2, i = usize(0)) {{ if (i < n) {{ continue({cont}, i + usize(1)); }} else {{ unit }}; {use} break u8(1); }}'
P+=[('swap two',1,two(5,6,L2('z, x',see('x','e')+see('z','f')))),
    ('swap contents right',1,two(5,6,L2('z, x',see('x','e','b - u8(5)')+see('z','f')))),
    ('swap contents wrong',0,two(5,0,L2('z, x',see('x','e','b - u8(5)')+see('z','f')))),
    ('kept contents right',1,two(5,0,L2('x, z',see('x','e','b - u8(5)')+see('z','f')))),
    ('same twice',0,two(5,6,L2('x, x',see('x','e')+see('z','f')))),
    ('one dropped',0,two(5,6,L2('z, z',see('x','e')+see('z','f'))))]
OPEN='let T { y: p, a: pa, d: pd } = o1; let oo = T { y: p, a: pa, d: pd }; '
def aside(edge,use): return IN%new(1,5,OPEN+f'loop (x = oo, q = p, i = usize(0)) {{ if (i < n) {{ if (c) {{ {edge} }} else {{ continue(x, q, i + usize(1)); }} }} else {{ unit }}; let T {{ y: ey, a: ea, d: ed }} = x; let r = loan_read(ed) {{ |s| {use} }}; done(T {{ y: ey, a: ea, d: ed }}); break r; }}','u8(0)')
USEQ='let j = ref_from_ptr(read, q, s); read(j@v)'
P+=[('ptr beside kept',1,aside('continue(x, q, i + usize(1));',USEQ)),
    ('ptr beside old',0,aside(new(9,5,'done(x); continue(o9, q, i + usize(1));','continue(x, q, i + usize(1));'),USEQ)),
    ('ptr beside new',1,aside(new(9,5,'done(x); continue(o9, y9, i + usize(1));','continue(x, q, i + usize(1));'),USEQ))]
# one Domain outside
def sh(d9,wrong): 
    mk='' 
    return IN%('let dq = lifetime_domain(); let dz = lifetime_domain(); let r = '+new(1,5,f'let t = if (c) {{ {new(9,5,"let S { y: u1, a: v1 } = o1; let e1 = loan_exclusive_read(dq) { |x| destroy(u1, x) }; deallocate(v1, erase_slot<N>(e1)); o9","o1",d9)} }} else {{ o1 }}; let S {{ y: u2, a: v2 }} = t; let e2 = loan_exclusive_read(dq) {{ |x| destroy(u2, x) }}; deallocate(v2, erase_slot<N>(e2)); u8(1)','u8(0)','dq')+'; finalize_domain(dq); finalize_domain(dz); r')
P+=[('outer domain same',1,sh('dq',0)),('outer domain other',0,sh('dz',1))]
def shl(d9): return IN%('let dq = lifetime_domain(); let dz = lifetime_domain(); let r = '+new(1,5,f'let t = loop (x = o1, i = usize(0)) {{ if (i < n) {{ if (c) {{ {new(9,5,"let S { y: u3, a: v3 } = x; let e3 = loan_exclusive_read(dq) { |h| destroy(u3, h) }; deallocate(v3, erase_slot<N>(e3)); continue(o9, i + usize(1));","break x;",d9)} }} else {{ continue(x, i + usize(1)); }} }} else {{ break x; }} }}; let S {{ y: u2, a: v2 }} = t; let e2 = loan_exclusive_read(dq) {{ |x| destroy(u2, x) }}; deallocate(v2, erase_slot<N>(e2)); u8(1)','u8(0)','dq')+'; finalize_domain(dq); finalize_domain(dz); r')
P+=[('loop outer domain same',1,shl('dq')),('loop outer domain other',0,shl('dz'))]
early='; finalize_domain(dq); '
P+=[('outer domain ended first',0,sh('dq',0).replace('let S { y: u2','finalize_domain(dq); let S { y: u2').replace('; finalize_domain(dq); finalize_domain(dz); r','; finalize_domain(dz); r'))]
# tags
def tag(first,cont,use): return IN%new(1,5,f'let v = if (c) {{ u8(0) }} else {{ u8(9) }}; let m = loop (m = {first}, i = usize(0)) {{ if (i < n) {{ {cont} }} else {{ break m; }} }}; {use}','u8(0)').replace('let m = loop (m','let f = loop (m')
NOARM=lambda no,got:f'match f {{ Got(o) => {{ done(o); {got} }}, No => {{ {no} }}, }}'
MV='match m { Got(o) => { continue(M::Got(o), i + usize(1)); }, No => { continue(M::No, i + usize(1)); }, }'
DROP='close(m); continue(M::No, i + usize(1));'
MAKE=new(9,5,'close(m); continue(M::Got(o9), i + usize(1));','continue(m, i + usize(1));')
BAD='let z = v - u8(5); z'
P+=[('tag kept, bad arm',0,tag('M::Got(o1)',MV,NOARM(BAD,'u8(1)'))),
    ('tag dropped wrong',0,tag('M::Got(o1)',DROP,NOARM(BAD,'u8(1)'))),
    ('tag dropped right',1,tag('M::Got(o1)',DROP,NOARM('u8(0)','u8(1)'))),
    ('tag replaced, bad arm',0,tag('M::Got(o1)',MAKE,NOARM(BAD,'u8(1)'))),
    ('tag made wrong',0,tag('M::No',MAKE,NOARM('u8(1)',BAD)).replace('let T { y','let T { y').replace('loop (m = M::No','loop (m = M::No').replace('let f =','done(o1); let f =')),
    ('tag none, bad arm',0,tag('M::No','continue(m, i + usize(1));',NOARM('u8(1)',BAD)).replace('let f =','done(o1); let f ='))]
ZZ=lambda way:IN%new(1,5,f'match try_allocate_one<N>() {{ None => {{ done(o1); u8(0) }}, Some(gz) => {{ let OneBacking {{ allocation: az, raw: wz }} = gz; let T {{ y: py, a: pa, d: pd }} = o1; let pz = into_slot<N>(wz); let z = loan_read(pd) {{ |s| initialize(pz, N {{ v: u8(3), k: u8(3) }}, s) }}; let ow = T {{ y: py, a: pa, d: pd }}; let t = {way}; let T {{ y: ty, a: ta, d: td }} = t; let e1 = loan_exclusive_read(td) {{ |x| destroy(z, x) }}; deallocate(az, erase_slot<N>(e1)); done(T {{ y: ty, a: ta, d: td }}); u8(1) }}, }}','u8(0)')
P+=[('domain of two roots, kept',1,ZZ('if (c) { ow } else { ow }')),
    ('domain of two roots, other',0,ZZ('if (c) { '+new(9,5,'done(ow); o9','ow')+' } else { ow }')),
    ('domain of two roots, loop',0,ZZ('loop (x = ow, i = usize(0)) { if (i < n) { '+new(9,5,'done(x); continue(o9, i + usize(1));','break x;')+' } else { break x; } }'))]
# HeapArray: the length goes with the value
def heap(body,ret='u8'): return f'''fn go(c: bool, n: usize) -> u8 {{ if (n >= usize(1)) {{ unit }} else {{ return u8(0); }}; match try_heap_array<u8>(n) {{ None => {{ u8(0) }}, Some(h) => {{ {body} }}, }} }}
fn main() -> unit {{ let a = go(true, usize(3)); let b = go(false, usize(1)); unit }}
'''
OTHER=lambda k,got,no:f'match try_heap_array<u8>({k}) {{ None => {{ {no} }}, Some(z) => {{ {got} }}, }}'
AT='let r = loan_read(t) { |s| read(element(array_span(s), usize(0))) }; release_heap(t); r'
P+=[('heap if same length',1,heap(f'let t = if (c) {{ {OTHER("n","release_heap(h); z","h")} }} else {{ h }}; {AT}')),
    ('heap if other length',0,heap(f'let t = if (c) {{ {OTHER("usize(0)","release_heap(h); z","h")} }} else {{ h }}; {AT}')),
    ('heap if leak',0,heap(f'let t = if (c) {{ {OTHER("n","z","h")} }} else {{ h }}; {AT}')),
    ('heap break same',1,heap(f'let t = loop (i = usize(0)) {{ if (i < n) {{ {OTHER("n","release_heap(h); break z;","break h;")} }} else {{ break h; }} }}; {AT}')),
    ('heap break other',0,heap(f'let t = loop (i = usize(0)) {{ if (i < n) {{ {OTHER("usize(0)","release_heap(h); break z;","break h;")} }} else {{ break h; }} }}; {AT}')),
    ('heap loop kept',1,heap(f'let t = loop (x = h, i = usize(0)) {{ if (i < n) {{ continue(x, i + usize(1)); }} else {{ break x; }} }}; {AT}')),
    ('heap loop same length',1,heap(f'let t = loop (x = h, i = usize(0)) {{ if (i < n) {{ {OTHER("n","release_heap(x); continue(z, i + usize(1));","break x;")} }} else {{ break x; }} }}; {AT}')),
    ('heap loop other length',0,heap(f'let t = loop (x = h, i = usize(0)) {{ if (i < n) {{ {OTHER("usize(0)","release_heap(x); continue(z, i + usize(1));","break x;")} }} else {{ break x; }} }}; {AT}'))]
def run(a,t):
    with tempfile.NamedTemporaryFile('w',suffix='.nl') as f:
        f.write(t); f.flush(); return subprocess.run([CC,*a,f.name],capture_output=True,text=True)
for n,good,t in P:
    if sys.argv[2:] and n not in sys.argv[2:]: continue
    if 'HeapArray' not in t and 'heap' not in n: t=HEAD+t
    r=run(['--check'],t); m=re.search(r'\[([A-Z0-9-]+)\]: (.*)',r.stderr)
    a='ok' if not r.returncode else m.group(1) if m else r.stderr[:80]
    if a=='ok' and run([],t).returncode: a='NO C'
    print('pass  ' if good else 'refuse',f'{n:26}',a,'' if (a=='ok')==bool(good) else '   <<<<< '+(m.group(2)[:90] if m else ''))
    if sys.argv[2:]: print(t,r.stderr)
