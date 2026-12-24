fn f(p: ptr<bool>, s: ref<read,LifetimeDomain>) -> unit { let r = ref_from_ptr(write, p, s); store(r, true) }
fn main() -> unit { match try_allocate_one<bool>() { None => { unit }, Some(gr) => {
 let OneBacking { allocation, raw } = gr; let own = allocation; let s0 = into_slot<bool>(raw); let d = lifetime_domain();
 let p = loan_read(d) { |z| initialize(s0, false, z) };
 loan_read(d) { |z| f(p, z) }; let q = loan_read(d) { |z| let r = ref_from_ptr(read, p, z); read(r) }; assert(q);
 let e = loan_exclusive_read(d) { |z| destroy(p, z) }; let k = erase_slot<bool>(e); deallocate(own, k); finalize_domain(d); unit }, } }
