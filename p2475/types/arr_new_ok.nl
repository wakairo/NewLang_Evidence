fn f(s: Slot<[u8; 2]>, z: ref<read,LifetimeDomain>) -> ptr<[u8; 2]> { initialize(s, [u8(4), u8(2)], z) }
fn main() -> unit { match try_allocate_one<[u8; 2]>() { None => { unit }, Some(gr) => {
 let OneBacking { allocation, raw } = gr; let own = allocation; let s0 = into_slot<[u8; 2]>(raw); let d = lifetime_domain();
 let p = loan_read(d) { |z| f(s0, z) };
 let q = loan_read(d) { |z| let r = ref_from_ptr(read, p, z); read(r) }; assert(q@[usize(0)] == u8(4));
 let e = loan_exclusive_read(d) { |z| destroy(p, z) }; let k = erase_slot<[u8; 2]>(e); deallocate(own, k); finalize_domain(d); unit }, } }
