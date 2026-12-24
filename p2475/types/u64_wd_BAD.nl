fn f(p: ptr<u64>, s: ref<read,LifetimeDomain>) -> u64 { let r = ref_from_ptr(read, p, s); read(r) }
fn main() -> unit { match try_allocate_one<u64>() { None => { unit }, Some(gr) => {
 let OneBacking { allocation, raw } = gr; let own = allocation; let s0 = into_slot<u64>(raw); let d = lifetime_domain();
 let p = loan_read(d) { |z| initialize(s0, u64(4), z) };
 let d2 = lifetime_domain(); let q = loan_read(d2) { |z| f(p, z) }; finalize_domain(d2);
 let e = loan_exclusive_read(d) { |z| destroy(p, z) }; let k = erase_slot<u64>(e); deallocate(own, k); finalize_domain(d); unit }, } }
