fn f(p: ptr<byte>, s: ref<read,LifetimeDomain>) -> byte { let r = ref_from_ptr(read, p, s); read(r) }
fn main() -> unit { match try_allocate_one<byte>() { None => { unit }, Some(gr) => {
 let OneBacking { allocation, raw } = gr; let own = allocation; let s0 = into_slot<byte>(raw); let d = lifetime_domain();
 let p = loan_read(d) { |z| initialize(s0, byte(4), z) };
 let d2 = lifetime_domain(); let q = loan_read(d2) { |z| f(p, z) }; finalize_domain(d2);
 let e = loan_exclusive_read(d) { |z| destroy(p, z) }; let k = erase_slot<byte>(e); deallocate(own, k); finalize_domain(d); unit }, } }
