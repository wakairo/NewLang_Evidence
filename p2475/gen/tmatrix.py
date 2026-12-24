"""Same helper programs for every element type. A row should read the same."""
import sys,os
T={ # name: (decl, type, value, other, equality of result expr r)
'u8':('','u8','u8(4)','u8(5)','{r} == u8(4)'),'u16':('','u16','u16(4)','u16(5)','{r} == u16(4)'),
'u32':('','u32','u32(4)','u32(5)','{r} == u32(4)'),'u64':('','u64','u64(4)','u64(5)','{r} == u64(4)'),
'i32':('','i32','i32(4)','i32(5)','{r} == i32(4)'),
'usize':('','usize','usize(4)','usize(5)','{r} == usize(4)'),'bool':('','bool','true','false','{r}'),
'byte':('','byte','byte(4)','byte(5)','{r} == byte(4)'),
'plain':('struct P { a: u16, b: u8 }\n','P','P { a: u16(4), b: u8(1) }','P { a: u16(5), b: u8(1) }','{r}@a == u16(4)'),
'node':('struct N { a: u16, n: Option<ptr<N>> }\n','N','N { a: u16(4), n: Option<ptr<N>>::None }','N { a: u16(5), n: Option<ptr<N>>::None }','{r}@a == u16(4)'),
'opt':('','Option<u8>','Option<u8>::Some(u8(4))','Option<u8>::None','match {r} {{ Some(v) => {{ v == u8(4) }}, None => {{ false }}, }}'),
'arr':('','[u8; 2]','[u8(4), u8(2)]','[u8(5), u8(2)]','{r}@[usize(0)] == u8(4)'),
}
S='ref<read,LifetimeDomain>'
def prog(d,t,v,helper,use,pre='',post=None):
    rel=post if post is not None else f'let e = loan_exclusive_read(d) {{ |z| destroy(p, z) }}; let k = erase_slot<{t}>(e); deallocate(own, k); finalize_domain(d); unit'
    return f'''{d}{helper}
fn main() -> unit {{ match try_allocate_one<{t}>() {{ None => {{ unit }}, Some(gr) => {{
 let OneBacking {{ allocation, raw }} = gr; let own = allocation; let s0 = into_slot<{t}>(raw); let d = lifetime_domain();
 let p = loan_read(d) {{ |z| initialize(s0, {v}, z) }};
 {use}
 {rel} }}, }} }}
'''
out={}
for n,(d,t,v,o,eq) in T.items():
    P=f'ptr<{t}>'
    get=f'fn f(p: {P}, s: {S}) -> {t} {{ let r = ref_from_ptr(read, p, s); read(r) }}'
    chk=lambda e:'let q = '+e+'; assert('+eq.format(r='q')+');'
    gone=f'let e = loan_exclusive_read(d) {{ |z| destroy(p, z) }}; let k = erase_slot<{t}>(e); deallocate(own, k);'
    out|={
    n+'_inline_ok':prog(d,t,v,'',chk('loan_read(d) { |z| let r = ref_from_ptr(read, p, z); read(r) }')),
    n+'_get_ok':prog(d,t,v,get,chk('loan_read(d) { |z| f(p, z) }')),
    n+'_get2_ok':prog(d,t,v,get+f'\nfn g(s: {S}, p: {P}) -> {t} {{ f(p, s) }}',chk('loan_read(d) { |z| g(z, p) }')),
    n+'_put_ok':prog(d,t,o,f'fn f(p: {P}, s: {S}) -> unit {{ let r = ref_from_ptr(write, p, s); store(r, {v}) }}','loan_read(d) { |z| f(p, z) }; '+chk('loan_read(d) { |z| let r = ref_from_ptr(read, p, z); read(r) }')),
    n+'_id_ok':prog(d,t,v,f'fn f(p: {P}) -> {P} {{ p }}','let q0 = f(p); '+chk('loan_read(d) { |z| let r = ref_from_ptr(read, q0, z); read(r) }')),
    n+'_idd_ok':prog(d,t,v,f'fn f(p: {P}, s: {S}) -> {P} {{ p }}','let q0 = loan_read(d) { |z| f(p, z) }; '+chk('loan_read(d) { |z| let r = ref_from_ptr(read, q0, z); read(r) }')),
    n+'_new_ok':prog(d,t,v,f'fn f(s: Slot<{t}>, z: {S}) -> {P} {{ initialize(s, {v}, z) }}',chk('loan_read(d) { |z| let r = ref_from_ptr(read, p, z); read(r) }')).replace(f'initialize(s0, {v}, z)','f(s0, z)'),
    n+'_rel_ok':prog(d,t,v,f'fn rel(d: LifetimeDomain, p: {P}, own: Allocation) -> unit {{ let e = loan_exclusive_read(d) {{ |z| destroy(p, z) }}; let k = erase_slot<{t}>(e); deallocate(own, k); finalize_domain(d) }}','',post='rel(d, p, own)'),
    n+'_uaf_BAD':prog(d,t,v,get,gone+' let q = loan_read(d) { |z| f(p, z) };',post='finalize_domain(d); unit'),
    n+'_wd_BAD':prog(d,t,v,get,'let d2 = lifetime_domain(); let q = loan_read(d2) { |z| f(p, z) }; finalize_domain(d2);'),
    n+'_dbl_BAD':prog(d,t,v,f'fn rel(d: LifetimeDomain, p: {P}, own: Allocation) -> unit {{ let e = loan_exclusive_read(d) {{ |z| destroy(p, z) }}; let k = erase_slot<{t}>(e); deallocate(own, k); finalize_domain(d) }}','rel(d, p, own);'),
    }
for k,s in out.items(): open(f'{sys.argv[1]}/{k}.nl','w').write(s)
