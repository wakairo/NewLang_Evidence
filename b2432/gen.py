import sys; sys.path.insert(0,'/tmp/w')
from gen import *
def w(f,t): open('/tmp/q/'+f,'w').write(t)
S,I=node(['next','prev'])
w('a1.nl',prog(1,S,I,''))
w('a2.nl',prog(2,S,I,''))
rd=lambda p,f,x:f'let {x} = loan_read(life) {{ |s| let r = ref_from_ptr(read, {p}, s); read(r@{f}) }};\n'
w('a2_pay.nl',prog(2,S,I,rd('p1','payload','x')+'assert(x == u8(2));'))
def wrn(n,p,f,v): return f'let {n} = loan_read(life) {{ |s| let w = ref_from_ptr(write, {p}, s); replace(w@{f}, {v}) }};\n'
some=lambda p:f'{O}::Some({p})'; none=f'{O}::None'
w('a2_link.nl',prog(2,S,I,wrn('o1','p0','next',some('p1'))))
seen=lambda l,x,v:f'let {x} = match {l} {{ None => {{ u8(0) }}, Some(q) => {{ loan_read(life) {{ |s| let r = ref_from_ptr(read, q, s); read(r@payload) }} }}, }};\nassert({x} == u8({v}));\n'
full=wrn('o1','p0','next',some('p1'))+wrn('o2','p1','prev',some('p0'))+rd('p0','next','l1')+seen('l1','x1',2)+rd('p1','prev','l2')+seen('l2','x2',1)
cut=wrn('o3','p0','next',none)+wrn('o4','p1','prev',none)
w('a2_full.nl',prog(2,S,I,full+cut))
w('a2_first.nl',prog(2,S,I,wrn('o1','p0','next',some('p1'))+rd('p0','next','l1')+seen('l1','x1',2)))
import re
t=open('/tmp/ev/v2417/pank/t2_inline.nl').read()
i=t.index('match jm {'); j=t.index('};',t.index('unit\n',t.index('Some(q)',i))) 
t1=t[:i]+t[j+2:]
w('t3_nojm.nl',t1)
# straight-line: every matched link write replaced by the known neighbour
def cutm(t,name,rep):
    i=t.index('match %s {'%name); d=0;k=t.index('{',i)
    for k in range(k,len(t)):
        d+= (t[k]=='{')-(t[k]=='}')
        if d==0: break
    return t[:i]+rep+t[k+2:]
W=lambda n,p,f,v: f'let {n} = loan_read(life) {{ |s| let w = ref_from_ptr(write, {p}, s); replace(w@{f}, {v}) }};'
t2=cutm(t1,'km',W('k4','c','prev',some('b')))
t2=cutm(t2,'rn',W('r1','c','prev','rp'))
t2=cutm(t2,'rp',W('r2','a','next','rn'))
w('t3_line.nl',t2)
# stale link: free b while a.next still names it; copy, move and overwrite the stale value only
stale=lambda extra='':(wrn('o1','p0','next',some('p1'))+
 'let ez = loan_exclusive_read(life) { |z| destroy(p1, z) }; let fz = erase_slot<Node>(ez); deallocate(al1, fz);\n'
 +rd('p0','next','st')+'let st2 = st;\n'+wrn('o2','p0','prev','st2')+wrn('o3','p0','next',none)+wrn('o4','p0','prev',none)+extra)
def fin(body): # drop generic cleanup of p1 for bodies which already freed it
    x=prog(2,S,I,body); k=x.rindex('let e1 ='); m=x.index('let e0 =',k); return x[:k]+x[m:]
w('s_stale.nl',fin(stale()))
# negatives
w('n_write_freed.nl',fin(wrn('o1','p0','next',some('p1'))+'let ez = loan_exclusive_read(life) { |z| destroy(p1, z) }; let fz = erase_slot<Node>(ez); deallocate(al1, fz);\n'+wrn('o5','p1','prev',none)))
base=wrn('o1','p0','next',some('p1'))+wrn('o2','p1','prev',some('p0'))
free1='let ez = loan_exclusive_read(life) { |z| destroy(p1, z) }; let fz = erase_slot<Node>(ez); deallocate(al1, fz);\n'
via=lambda l,act:rd('p0','next',l)+f'let xx = match {l} {{ None => {{ u8(0) }}, Some(q) => {{ {act} }}, }};\n'
w('n_unlink_forgot_read.nl',fin(base+free1+via('l9','loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) }')))
w('n_unlink_forgot_write.nl',fin(base+free1+rd('p0','next','l9')+'match l9 { None => { unit }, Some(q) => { let oo = loan_read(life) { |s| let w = ref_from_ptr(write, q, s); replace(w@prev, '+none+') }; unit }, };\n'))
w('n_leak.nl',prog(2,S,I,base).replace('deallocate(al1, f1);','',1) if False else re.sub(r'(?s)(.*)let e1 = .*?deallocate\(al1, f1\);',r'\1',prog(2,S,I,base)))
w('n_double.nl',prog(2,S,I,base+free1))
w('n_domain_early.nl',prog(2,S,I,base+'finalize_domain(life);\n'))
w('p_half_unlink.nl',fin(base+free1)) # stale link never followed: allowed by 3.2b
w('a3.nl',prog(3,S,I,''))
CP=('struct Pair { a: u8, b: u8 }',lambda i:'Pair { a: u8(%d), b: u8(%d) }'%(i+1,i+101))
for n in (2,3,4,8): w(f'c{n}.nl',prog(n,CP[0],CP[1],'',ty='Pair'))
for n in (4,8): w(f'a{n}.nl',prog(n,S,I,''))
# list of 4: 0<->1<->2<->3, then remove 1 and 2, verify, reverse free order is generic
def conn(i,j,k): return wrn(f'cx{k}','p%d'%i,'next',some('p%d'%j))+wrn(f'cy{k}','p%d'%j,'prev',some('p%d'%i))
w('l4.nl',prog(4,S,I,conn(0,1,0)+conn(1,2,1)+conn(2,3,2)+rd('p1','next','m1')+seen('m1','sv1',3)+rd('p2','prev','m2')+seen('m2','sv2',2)
  +conn(0,2,3)+conn(0,3,4)+rd('p0','next','m3')+seen('m3','sv3',4)+rd('p3','prev','m4')+seen('m4','sv4',1)))
# not name dependent: other names, other order of source links, extra unused helper
t=open('/tmp/q/t3_line.nl').read()
w('g_names.nl',re.sub(r'\bpayload\b','val',re.sub(r'\bprev\b','up',re.sub(r'\bnext\b','down',re.sub(r'\bNode\b','Item',t)))))
w('g_swap.nl',t.replace('struct Node { next: Option<ptr<Node>>, prev: Option<ptr<Node>>','struct Node { prev: Option<ptr<Node>>, next: Option<ptr<Node>>').replace('Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None','Node { prev: Option<ptr<Node>>::None, next: Option<ptr<Node>>::None'))
w('g_fn.nl',t.replace('fn main()','fn unused(x: u8) -> u8 { x }\nfn main()'))
w('g_struct.nl',t.replace('fn main()','struct Pair { a: u8, b: u8 }\nfn main()'))
w('g_one.nl',prog(3,*node(['next']),''))
w('g_three.nl',prog(3,*node(['next','prev','child']),''))
# separate domains per node

w('l4b.nl',open('/tmp/q/l4.nl').read())
al=lambda T,I,d,x,n:f'match try_allocate_one<{T}>() {{ None => {{ {n} }}, Some(g{x}) => {{ let {d} = lifetime_domain(); let OneBacking {{ allocation, raw }} = g{x}; let al{x} = allocation; let v{x} = into_slot<{T}>(raw); let p{x} = loan_read({d}) {{ |s| initialize(v{x}, {I}, s) }};\n'
fr=lambda T,d,x:f'let e{x} = loan_exclusive_read({d}) {{ |z| destroy(p{x}, z) }}; let f{x} = erase_slot<{T}>(e{x}); deallocate(al{x}, f{x});\n'
for tag,St,I0,T in (('c',CP[0],CP[1](0),'Pair'),('a',S,I(0),'Node')):
    one=lambda x:al(T,I0,f'd{x}',x,'unit')+fr(T,f'd{x}',x)+f'finalize_domain(d{x}); unit }}, }};\n'
    w(f'q_{tag}_seq2.nl',St+'\nfn main() -> unit {\n'+one(0)+one(1)+'unit }\n')
    w(f'q_{tag}_seq3.nl',St+'\nfn main() -> unit {\n'+one(0)+one(1)+one(2)+'unit }\n')
    w(f'q_{tag}_loop.nl',St+'\nfn main() -> unit {\nlet done = loop(i = usize(0)) { if (i < usize(3)) {\n'+one(0).rstrip()[:-1]+';\ncontinue(i + usize(1)); } else { break i; } };\nunit }\n')
    w(f'q_{tag}_dom2.nl',St+'\nfn main() -> unit {\n'+al(T,I0,'d0',0,'unit')+al(T,I0,'d1',1,fr(T,'d0',0)+'finalize_domain(d0); unit')+fr(T,'d0',0)+'finalize_domain(d0);\n'+fr(T,'d1',1)+'finalize_domain(d1); unit }, } }, }\n}\n')
    x=prog(3,St,I if tag=='a' else CP[1],'',ty=T); k=x.rindex('let e2'); 
    w(f'q_{tag}_order.nl',x[:k]+fr(T,'life',0)+fr(T,'life',2)+fr(T,'life',1)+x[x.rindex('finalize_domain'):])
for nm in ('q_c_loop','q_c_seq3','c3','t3_line'):
    t=open(f'/tmp/q/{nm}.nl').read(); i='0' 
    dl=re.search(r'deallocate\(al0, f0\);',t)
    if nm.startswith('q_c'):
        w(f'x_{nm}_leak.nl',t.replace('let e0 = loan_exclusive_read(d0) { |z| destroy(p0, z) }; let f0 = erase_slot<Pair>(e0); deallocate(al0, f0);\n',''))
        w(f'x_{nm}_early.nl',t.replace('let e0 =','finalize_domain(d0); let e0 =').replace('finalize_domain(d0); unit','unit'))
        w(f'x_{nm}_double.nl',t.replace('finalize_domain(d0); unit','deallocate(al0, f0); finalize_domain(d0); unit'))
        w(f'x_{nm}_nodealloc.nl',t.replace('deallocate(al0, f0);',''))
# next iteration uses an ended original: carry the ptr out through an outer place is not expressible for a fresh ptr -> use after release in the same iteration
t=open('/tmp/q/q_c_loop.nl').read()
w('x_q_c_loop_after.nl',t.replace('finalize_domain(d0); unit','let rr = loan_read(d0) { |s| let r = ref_from_ptr(read, p0, s); read(r) }; finalize_domain(d0); unit'))
t=open('/tmp/q/t3_line.nl').read()
w('x_t3_leak_mid.nl',t.replace('deallocate(allocation_b, full_b);\n                            deallocate(allocation_a','deallocate(allocation_a',1))
w('x_t3_use_removed.nl',t.replace('let ac_link =','let zz = loan_read(life) { |s| let r = ref_from_ptr(read, b, s); read(r@next) }; let ac_link ='))
i=t.index('let r1 ='); j=t.index('\n',i)
w('x_t3_half.nl',t[:t.index('let r2 =')]+t[t.index('};',t.index('let r2 ='))+2:])
t=open('/tmp/q/t3_line.nl').read()
w('x_t3_leak_mid.nl',re.sub(r'(let full_b = erase_slot<Node>\(vacant_b\);\s*)deallocate\(allocation_b, full_b\);(\s*let ac_link)',r'\1\2',t))
# continuation after the inner grant: outer node p0 changed inside the arm
def jn(inner,after,none='unit'):
    return (S+'\nfn main() -> unit {\n'+al('Node',I(0),'life','0','unit')+
     f'match try_allocate_one<Node>() {{ None => {{ {none} }}, Some(g1) => {{ let OneBacking {{ allocation, raw }} = g1; let al1 = allocation; let v1 = into_slot<Node>(raw); let p1 = loan_read(life) {{ |s| initialize(v1, {I(1)}, s) }};\n'
     +inner+fr('Node','life',1)+'unit }, };\n'+after+fr('Node','life',0)+'finalize_domain(life); unit }, }\n}\n')
follow=rd('p0','next','zz')+'let zv = match zz { None => { u8(0) }, Some(q) => { loan_read(life) { |s| let r = ref_from_ptr(read, q, s); read(r@payload) } }, };\n'
w('j_plain.nl',jn('',''))
w('j_unlinked.nl',jn(base+wrn('u1','p0','next',none),follow+'assert(zv == u8(0));\n'))
w('j_stale_untouched.nl',jn(wrn('o1','p0','next',some('p1')),''))
w('j_stale_follow.nl',jn(wrn('o1','p0','next',some('p1')),follow))
w('j_stale_overwrite.nl',jn(wrn('o1','p0','next',some('p1')),wrn('u2','p0','next',none)+follow+'assert(zv == u8(0));\n'))
w('j_payload.nl',jn('let k = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w, Node { next: '+none+', prev: '+none+', payload: u8(9) }) };\n',rd('p0','payload','y')))

# ordinary Copy pair: outer heap object changed inside the arm, then used after the join
def jc(inner,after):
    P='Pair'; I0=CP[1](0); I1=CP[1](1)
    return (CP[0]+'\nfn main() -> unit {\n'+al(P,I0,'life','0','unit')+
     f'match try_allocate_one<Pair>() {{ None => {{ unit }}, Some(g1) => {{ let OneBacking {{ allocation, raw }} = g1; let al1 = allocation; let v1 = into_slot<Pair>(raw); let p1 = loan_read(life) {{ |s| initialize(v1, {I1}, s) }};\n'
     +inner+fr(P,'life',1)+'unit }, };\n'+after+fr(P,'life',0)+'finalize_domain(life); unit }, }\n}\n')
w('jc_plain.nl',jc('',''))
w('jc_change.nl',jc('let k = loan_read(life) { |s| let w = ref_from_ptr(write, p0, s); replace(w, Pair { a: u8(9), b: u8(9) }) };\n',''))
