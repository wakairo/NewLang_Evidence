fn f(p: ptr<u8>, dd: ref<read,LifetimeDomain>) -> bool { let r = ref_from_ptr(read, p, dd); let v = read(r); if (v == u8(4)) { return true; } else { return false; } }
fn main() -> unit { match try_allocate_one<u8>() { None => { unit }, Some(gr) => {
 let OneBacking { allocation, raw } = gr; let own = allocation; let s0 = into_slot<u8>(raw); let d = lifetime_domain();
 let p = loan_read(d) { |z| initialize(s0, u8(4), z) };
 let q = loan_read(d) { |z| f(p, z) }; assert(q); let e = loan_exclusive_read(d) { |z| destroy(p, z) }; let k = erase_slot<u8>(e); deallocate(own, k); finalize_domain(d); unit }, } }
