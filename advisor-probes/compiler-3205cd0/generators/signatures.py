import itertools,os
D={'u8':('', 'u8','u8(4)','read(r)','u8','u8(4)'),
 'u32':('', 'u32','u32(4)','read(r)','u32','u32(4)'),
 'plain':('struct T { a: u16, b: u8 }\n','T','T { a: u16(4), b: u8(1) }','read(r@a)','u16','u16(4)'),
 'node':('struct T { a: u16, next: Option<ptr<T>> }\n','T','T { a: u16(4), next: Option<ptr<T>>::None }','read(r@a)','u16','u16(4)'),
 'node2':('struct T { a: u16, next: Option<ptr<T>>, prev: Option<ptr<T>> }\n','T','T { a: u16(4), next: Option<ptr<T>>::None, prev: Option<ptr<T>>::None }','read(r@a)','u16','u16(4)')}
def w(n,s): open(n+'.nl','w').write(s+'\n')
def main(decl,ty,init,fns,use,end=None):
    end=end or f'let e = loan_exclusive_read(d) {{ |z| destroy(p, z) }}; let k = erase_slot<{ty}>(e); deallocate(own, k); finalize_domain(d); unit'
    return f'''{decl}{fns}
fn main() -> unit {{ match try_allocate_one<{ty}>() {{ None => {{ unit }}, Some(gr) => {{
 let OneBacking {{ allocation, raw }} = gr; let own = allocation; let s0 = into_slot<{ty}>(raw); let d = lifetime_domain();
 let p = loan_read(d) {{ |z| initialize(s0, {init}, z) }};
 {use}
 {end} }}, }} }}'''
for t,(decl,ty,init,rd,rt,val) in D.items():
    S='s: ref<read,LifetimeDomain>'
    bump=rd.replace('read(','store(')[:-1]+', '+val+')'
    A={
    'get':(f'fn f(p: ptr<{ty}>, {S}) -> {rt} {{ let r = ref_from_ptr(read, p, s); {rd} }}', f'let q = loan_read(d) {{ |z| f(p, z) }}; assert(q == {val});'),
    'getrev':(f'fn f({S}, p: ptr<{ty}>) -> {rt} {{ let r = ref_from_ptr(read, p, s); {rd} }}', f'let q = loan_read(d) {{ |z| f(z, p) }}; assert(q == {val});'),
    'getfwd':(f'fn f(p: ptr<{ty}>, {S}) -> {rt} {{ let r = ref_from_ptr(read, p, s); {rd} }}\nfn g(p: ptr<{ty}>, {S}) -> {rt} {{ f(p, s) }}', f'let q = loan_read(d) {{ |z| g(p, z) }}; assert(q == {val});'),
    'put':(f'fn f(p: ptr<{ty}>, {S}) -> unit {{ let r = ref_from_ptr(write, p, s); {bump} }}', 'loan_read(d) { |z| f(p, z) };'),
    'noop':(f'fn f(p: ptr<{ty}>) -> unit {{ unit }}','f(p);'),
    'id':(f'fn f(p: ptr<{ty}>) -> ptr<{ty}> {{ p }}', f'let q = f(p); let v = loan_read(d) {{ |z| let r = ref_from_ptr(read, q, z); {rd} }}; assert(v == {val});'),
    'inline':('', f'let q = loan_read(d) {{ |z| let r = ref_from_ptr(read, p, z); {rd} }}; assert(q == {val});'),
    }
    for k,(f,u) in A.items(): w(f'{t}_{k}_ok',main(decl,ty,init,f,u))
    rel=f'fn rel(d: LifetimeDomain, p: ptr<{ty}>, own: Allocation) -> unit {{ let e = loan_exclusive_read(d) {{ |z| destroy(p, z) }}; let k = erase_slot<{ty}>(e); deallocate(own, k); finalize_domain(d) }}'
    w(f'{t}_rel_ok',main(decl,ty,init,rel,'','rel(d, p, own)'))
    w(f'{t}_relfwd_ok',main(decl,ty,init,rel+f'\nfn rel2(own: Allocation, p: ptr<{ty}>, d: LifetimeDomain) -> unit {{ rel(d, p, own) }}','','rel2(own, p, d)'))
    get=A['get'][0]
    # negatives
    w(f'{t}_uafget_BAD',main(decl,ty,init,get,'',f'let e = loan_exclusive_read(d) {{ |z| destroy(p, z) }}; let q = loan_read(d) {{ |z| f(p, z) }}; let k = erase_slot<{ty}>(e); deallocate(own, k); finalize_domain(d); unit'))
    w(f'{t}_wrongdom_BAD',main(decl,ty,init,get,'let d2 = lifetime_domain(); let q = loan_read(d2) { |z| f(p, z) }; finalize_domain(d2);'))
    w(f'{t}_uafwd_BAD',main(decl,ty,init,A['getfwd'][0],'',f'let e = loan_exclusive_read(d) {{ |z| destroy(p, z) }}; let q = loan_read(d) {{ |z| g(p, z) }}; let k = erase_slot<{ty}>(e); deallocate(own, k); finalize_domain(d); unit'))
    w(f'{t}_dblrel_BAD',main(decl,ty,init,rel,'','rel(d, p, own); rel(d, p, own)'))
    w(f'{t}_leakrel_BAD',main(decl,ty,init,rel.replace(' deallocate(own, k);',''),'','rel(d, p, own)'))
    w(f'{t}_wrongdomrel_BAD',main(decl,ty,init,rel,'','let d2 = lifetime_domain(); rel(d2, p, own); finalize_domain(d)'))
