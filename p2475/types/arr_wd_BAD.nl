fn f(p: ptr<[u8; 2]>, s: ref<read,LifetimeDomain>) -> [u8; 2] { let r = ref_from_ptr(read, p, s); read(r) }
fn main() -> unit { match try_allocate_one<[u8; 2]>() { None => { unit }, Some(gr) => {
 let OneBacking { allocation, raw } = gr; let own = allocation; let s0 = into_slot<[u8; 2]>(raw); let d = lifetime_domain();
 let p = loan_read(d) { |z| initialize(s0, [u8(4), u8(2)], z) };
 let d2 = lifetime_domain(); let q = loan_read(d2) { |z| f(p, z) }; finalize_domain(d2);
 let e = loan_exclusive_read(d) { |z| destroy(p, z) }; let k = erase_slot<[u8; 2]>(e); deallocate(own, k); finalize_domain(d); unit }, } }
