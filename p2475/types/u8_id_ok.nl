fn f(p: ptr<u8>) -> ptr<u8> { p }
fn main() -> unit { match try_allocate_one<u8>() { None => { unit }, Some(gr) => {
 let OneBacking { allocation, raw } = gr; let own = allocation; let s0 = into_slot<u8>(raw); let d = lifetime_domain();
 let p = loan_read(d) { |z| initialize(s0, u8(4), z) };
 let q0 = f(p); let q = loan_read(d) { |z| let r = ref_from_ptr(read, q0, z); read(r) }; assert(q == u8(4));
 let e = loan_exclusive_read(d) { |z| destroy(p, z) }; let k = erase_slot<u8>(e); deallocate(own, k); finalize_domain(d); unit }, } }
