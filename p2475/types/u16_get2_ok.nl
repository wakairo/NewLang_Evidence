fn f(p: ptr<u16>, s: ref<read,LifetimeDomain>) -> u16 { let r = ref_from_ptr(read, p, s); read(r) }
fn g(s: ref<read,LifetimeDomain>, p: ptr<u16>) -> u16 { f(p, s) }
fn main() -> unit { match try_allocate_one<u16>() { None => { unit }, Some(gr) => {
 let OneBacking { allocation, raw } = gr; let own = allocation; let s0 = into_slot<u16>(raw); let d = lifetime_domain();
 let p = loan_read(d) { |z| initialize(s0, u16(4), z) };
 let q = loan_read(d) { |z| g(z, p) }; assert(q == u16(4));
 let e = loan_exclusive_read(d) { |z| destroy(p, z) }; let k = erase_slot<u16>(e); deallocate(own, k); finalize_domain(d); unit }, } }
