fn f(p: ptr<byte>, s: ref<read,LifetimeDomain>) -> unit { let r = ref_from_ptr(write, p, s); store(r, byte(4)) }
fn main() -> unit { match try_allocate_one<byte>() { None => { unit }, Some(gr) => {
 let OneBacking { allocation, raw } = gr; let own = allocation; let s0 = into_slot<byte>(raw); let d = lifetime_domain();
 let p = loan_read(d) { |z| initialize(s0, byte(5), z) };
 loan_read(d) { |z| f(p, z) }; let q = loan_read(d) { |z| let r = ref_from_ptr(read, p, z); read(r) }; assert(q == byte(4));
 let e = loan_exclusive_read(d) { |z| destroy(p, z) }; let k = erase_slot<byte>(e); deallocate(own, k); finalize_domain(d); unit }, } }
