fn f(s: Slot<u64>, z: ref<read,LifetimeDomain>) -> ptr<u64> { initialize(s, u64(4), z) }
fn main() -> unit { match try_allocate_one<u64>() { None => { unit }, Some(gr) => {
 let OneBacking { allocation, raw } = gr; let own = allocation; let s0 = into_slot<u64>(raw); let d = lifetime_domain();
 let p = loan_read(d) { |z| f(s0, z) };
 let q = loan_read(d) { |z| let r = ref_from_ptr(read, p, z); read(r) }; assert(q == u64(4));
 let e = loan_exclusive_read(d) { |z| destroy(p, z) }; let k = erase_slot<u64>(e); deallocate(own, k); finalize_domain(d); unit }, } }
