import os,itertools
O='/tmp/w/n/'
L='Option<ptr<Node>>'
N=f'struct Node {{ v: u16, next: {L}, on: bool }}\n'
def rd(b): return f'loan_read(d) {{ |s| {b} }}'
def follow(p='p',val=2): return rd(f'let r = ref_from_ptr(read, {p}, s); match read(r@next) {{ None => {{ unit }}, Some(k) => {{ let o = ref_from_ptr(read, k, s); let w = read(o@v); assert(w == u16({val})); unit }} }}')+';\n'
def st(p,x): return rd(f'let r = ref_from_ptr(write, {p}, s); store(r@next, {x})')+';\n'
S=lambda q:f'{L}::Some({q})'
NO=f'{L}::None'
FREEQ='let eq = loan_exclusive_read(d) { |z| destroy(q, z) }; let mq = erase_slot<Node>(eq); deallocate(aq, mq);\n'
def prog(helpers,body,after,freeq=FREEQ):
    return N+helpers+f'''
fn run(c: bool, n: usize) -> unit {{
 match try_allocate_one<Node>() {{ None => {{ unit }}, Some(g) => {{
  let OneBacking {{ allocation, raw }} = g; let ap = allocation; let sp = into_slot<Node>(raw);
  let d = lifetime_domain();
  let p = loan_read(d) {{ |s| initialize(sp, Node {{ v: u16(1), next: {NO}, on: false }}, s) }};
  match try_allocate_one<Node>() {{ None => {{ unit }}, Some(h) => {{
   let OneBacking {{ allocation, raw }} = h; let aq = allocation; let sq = into_slot<Node>(raw);
   let q = loan_read(d) {{ |s| initialize(sq, Node {{ v: u16(2), next: {NO}, on: true }}, s) }};
   {body}   {freeq}   {after}   unit }}, }};
  let ep = loan_exclusive_read(d) {{ |z| destroy(p, z) }}; let mp = erase_slot<Node>(ep); deallocate(ap, mp);
  finalize_domain(d); unit }}, }}
}}
fn main() -> unit {{ run(true, usize(3)); run(false, usize(0)); unit }}
'''
def pair(name,h,body,after_ok,after_bad,body_bad=None,**k):
    open(O+name+'_ok.nl','w').write(prog(h,body,after_ok,**k))
    open(O+name+'_BAD.nl','w').write(prog(h,body if body_bad is None else body_bad,after_bad,**k))
lk=st('p',S('q')); cl=st('p',NO); F=follow()
pair('01_direct','',lk+F+cl,F,F,lk+F)
cp='fn cp(a: ref<write,Node>, b: ref<read,Node>) -> unit { store(a@next, read(b@next)) }\n'
docp=rd('cp(ref_from_ptr(write, p, s), ref_from_ptr(read, q, s))')+';\n'
pair('02_helper_copy',cp,st('q',S('q'))+docp+F,'',F)
clh=f'fn cl(a: ref<write,Node>) -> unit {{ store(a@next, {NO}) }}\nfn no(a: ref<write,Node>) -> unit {{ store(a@on, true) }}\nfn clc(a: ref<write,Node>, c: bool) -> unit {{ if (c) {{ store(a@next, {NO}) }} else {{ unit }} }}\n'
call=lambda f,x='':rd(f'{f}(ref_from_ptr(write, p, s){x})')+';\n'
pair('03_helper_clear',clh,lk+call('cl'),F,F,lk+call('no'))
pair('04_helper_condclear',clh,lk+call('clc',', c')+F,'',F)
sw=rd('swap(ref_from_ptr(write, p, s)@next, ref_from_ptr(write, q, s)@next)')+';\n'
sw2=rd('let x = ref_from_ptr(write, p, s); let y = ref_from_ptr(write, q, s); swap(x@next, y@next)')+';\n'
pair('05_swap_link','',lk+sw2,F,F,st('q',S('q'))+sw2)
swn=rd('swap(ref_from_ptr(write, p, s), ref_from_ptr(write, q, s))')+';\n'
pair('06_swap_node','',lk+swn,F,F,st('q',S('q'))+swn)
swh='fn sw(a: ref<write,Node>, b: ref<write,Node>) -> unit { swap(a@next, b@next) }\n'
dsw=rd('sw(ref_from_ptr(write, p, s), ref_from_ptr(write, q, s))')+';\n'
pair('07_swap_helper',swh,lk+dsw,F,F,st('q',S('q'))+dsw)
swc=rd('let x = ref_from_ptr(write, p, s); let y = ref_from_ptr(write, q, s); if (c) { swap(x@next, y@next) } else { unit }')+';\n'
pair('08_swap_arm','',lk+swc+cl,F,F,lk+swc)
nx=f'fn nx(a: ref<read,Node>) -> {L} {{ read(a@next) }}\n'
getl='let l = '+rd('nx(ref_from_ptr(read, p, s))')+';\n'
fl=rd('match l { None => { unit }, Some(k) => { let o = ref_from_ptr(read, k, s); let w = read(o@v); assert(w == u16(2)); unit } }')+';\n'
pair('09_helper_ret',nx,lk+getl+fl,'',fl)
tk='let (old, eq) = loan_exclusive_read(d) { |z| let (o, e) = take(q, z); (o, e) };\n'
tk1='let eq = loan_exclusive_read(d) { |z| let (old, e) = take(q, z); let ov = old; let vv = loan_read(ov) { |rr| read(rr@v) }; assert(vv == u16(2)); e };\n'
rel='let mq = erase_slot<Node>(eq); deallocate(aq, mq);\n'
pair('10_take','',lk+F+cl,F,F,lk+F,freeq=tk1+rel)
re=tk1+f'let q2 = loan_read(d) {{ |s| initialize(eq, Node {{ v: u16(2), next: {NO}, on: true }}, s) }};\n'
fr2='let e2 = loan_exclusive_read(d) { |z| destroy(q2, z) }; let mq = erase_slot<Node>(e2); deallocate(aq, mq);\n'
open(O+'11_reuse_ok.nl','w').write(prog('',lk+re+st('p',S('q2'))+F+cl,F,fr2))
open(O+'11_reuse_BAD.nl','w').write(prog('',lk+re+F+cl,F,fr2))
pair('12_double_take','','', '','',freeq=tk1+rel)
open(O+'12_double_take_BAD.nl','w').write(prog('','','',tk1+tk1.replace('eq','e9')+rel))
open(O+'13_take_leak_BAD.nl','w').write(prog('','','',tk1+'deallocate(aq);\n'))
tkd='let dd = lifetime_domain();\n'+tk1.replace('(d)','(dd)')+rel+'finalize_domain(dd);\n'
open(O+'14_take_domain_BAD.nl','w').write(prog('','','',tkd))
lp=lambda b:f'loop (i = usize(0)) {{ if (i < n) {{ {b} continue(i + usize(1)); }} else {{ break unit; }} }};\n'
pair('15_loop_link','',lp(lk)+cl,F,F,lp(lk))
def inner(end,first): return lp(f'''{first} match try_allocate_one<Node>() {{ None => {{ unit }}, Some(t) => {{
 let OneBacking {{ allocation, raw }} = t; let at = allocation; let zt = into_slot<Node>(raw);
 let t1 = loan_read(d) {{ |s| initialize(zt, Node {{ v: u16(2), next: {NO}, on: true }}, s) }};
 {st('p',S('t1'))} {F} {end}
 let et = loan_exclusive_read(d) {{ |z| destroy(t1, z) }}; let mt = erase_slot<Node>(et); deallocate(at, mt); unit }}, }};''')
pair('16_loop_alloc','',inner(cl,F),'','',inner('',F))
H=f'struct H {{ l: {L}, z: u8 }}\n'
hh=f'let h2 = H {{ l: {S("q")}, z: u8(1) }}; let H {{ l, z }} = h2;\n'
pair('17_holder',H,hh+fl,'',fl)
both=lambda a,b:f'if (c) {{ {a} unit }} else {{ {b} unit }};\n'
pair('18_if_clear','',lk+both(cl,cl),F,F,lk+both(cl,''))
swself=rd('let x = ref_from_ptr(write, p, s); swap(x@next, x@next)')+';\n'
pair('19_swap_self','',lk+swself+F+cl,F,F,lk+swself+F)
swl=lp(rd('let x = ref_from_ptr(write, p, s); let y = ref_from_ptr(write, q, s); swap(x@next, y@next)')+';')
pair('20_swap_loop','',lk+swl+cl,F,F,lk+swl)
# facts
def f(n,s): open(O+n+'.nl','w').write(s)
W='loan_write({0}) {{ |a| loan_write({1}) {{ |b| swap(a, b) }} }};'
hs='fn sw(a: ref<write,u8>, b: ref<write,u8>) -> unit { swap(a, b) }\n'
for nm,h,s in [('dir','',W.format('x','y')),('hlp',hs,'loan_write(x) { |a| loan_write(y) { |b| sw(a, b) } };'),('arm','','if (c) { '+W.format('x','y')+' unit } else { unit };')]:
  for v,ok in(('x',0),('y',1)):
    if nm=='arm': ok=0
    f(f'30_fact_{nm}_{v}_{"ok" if ok else "BAD"}',h+f'fn g(c: bool) -> unit {{ let x = u8(1); let y = u8(255); {s} let z = {v} + u8(1); assert(z == u8(2)); unit }}\nfn main() -> unit {{ g(true); unit }}\n')
f('31_idx_BAD','fn main() -> unit { let t: Array<u8, 2> = [u8(5), u8(6)]; let x = usize(1); let y = usize(7); '+W.format('x','y')+' let w = t[x]; unit }\n')
f('31_idx_ok','fn main() -> unit { let t: Array<u8, 2> = [u8(5), u8(6)]; let x = usize(7); let y = usize(1); '+W.format('x','y')+' let w = t[x]; assert(w == u8(6)); unit }\n')
f('32_loopfact_BAD','fn g(n: usize) -> unit { let x = u8(1); let y = u8(255); loop (i = usize(0)) { if (i < n) { '+W.format('x','y')+' continue(i + usize(1)); } else { break unit; } }; let z = x + u8(1); unit }\nfn main() -> unit { g(usize(1)); unit }\n')
