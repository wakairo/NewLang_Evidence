fn f(p: ptr<u64>, s: ref<read,LifetimeDomain>) -> unit { let r = ref_from_ptr(write, p, s); store(r, u64(4)) }
fn main() -> unit { match try_allocate_one<u64>() { None => { unit }, Some(gr) => {
 let OneBacking { allocation, raw } = gr; let own = allocation; let s0 = into_slot<u64>(raw); let d = lifetime_domain();
 let p = loan_read(d) { |z| initialize(s0, u64(5), z) };
 loan_read(d) { |z| f(p, z) }; let q = loan_read(d) { |z| let r = ref_from_ptr(read, p, z); read(r) }; assert(q == u64(4));
 let e = loan_exclusive_read(d) { |z| destroy(p, z) }; let k = erase_slot<u64>(e); deallocate(own, k); finalize_domain(d); unit }, } }
