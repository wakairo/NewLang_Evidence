fn f(p: ptr<bool>, s: ref<read,LifetimeDomain>) -> bool { let r = ref_from_ptr(read, p, s); read(r) }
fn g(s: ref<read,LifetimeDomain>, p: ptr<bool>) -> bool { f(p, s) }
fn main() -> unit { match try_allocate_one<bool>() { None => { unit }, Some(gr) => {
 let OneBacking { allocation, raw } = gr; let own = allocation; let s0 = into_slot<bool>(raw); let d = lifetime_domain();
 let p = loan_read(d) { |z| initialize(s0, true, z) };
 let q = loan_read(d) { |z| g(z, p) }; assert(q);
 let e = loan_exclusive_read(d) { |z| destroy(p, z) }; let k = erase_slot<bool>(e); deallocate(own, k); finalize_domain(d); unit }, } }
