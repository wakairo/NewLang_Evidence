fn f(p: ptr<u8>, s: ref<read,LifetimeDomain>) -> u8 { let r = ref_from_ptr(read, p, s); read(r) }
fn g(p: ptr<u8>, s: ref<read,LifetimeDomain>) -> u8 { f(p, s) }
fn h(s: ref<read,LifetimeDomain>, p: ptr<u8>) -> u8 { g(p, s) }
fn main() -> unit { match try_allocate_one<u8>() { None => { unit }, Some(gr) => {
 let OneBacking { allocation, raw } = gr; let own = allocation; let s0 = into_slot<u8>(raw); let d = lifetime_domain();
 let p = loan_read(d) { |z| initialize(s0, u8(4), z) };
 let q = loan_read(d) { |z| h(z, p) }; assert(q == u8(4)); let e = loan_exclusive_read(d) { |z| destroy(p, z) }; let k = erase_slot<u8>(e); deallocate(own, k); finalize_domain(d); unit }, } }
