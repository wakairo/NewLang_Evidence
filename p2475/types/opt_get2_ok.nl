fn f(p: ptr<Option<u8>>, s: ref<read,LifetimeDomain>) -> Option<u8> { let r = ref_from_ptr(read, p, s); read(r) }
fn g(s: ref<read,LifetimeDomain>, p: ptr<Option<u8>>) -> Option<u8> { f(p, s) }
fn main() -> unit { match try_allocate_one<Option<u8>>() { None => { unit }, Some(gr) => {
 let OneBacking { allocation, raw } = gr; let own = allocation; let s0 = into_slot<Option<u8>>(raw); let d = lifetime_domain();
 let p = loan_read(d) { |z| initialize(s0, Option<u8>::Some(u8(4)), z) };
 let q = loan_read(d) { |z| g(z, p) }; assert(match q { Some(v) => { v == u8(4) }, None => { false }, });
 let e = loan_exclusive_read(d) { |z| destroy(p, z) }; let k = erase_slot<Option<u8>>(e); deallocate(own, k); finalize_domain(d); unit }, } }
