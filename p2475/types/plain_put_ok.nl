struct P { a: u16, b: u8 }
fn f(p: ptr<P>, s: ref<read,LifetimeDomain>) -> unit { let r = ref_from_ptr(write, p, s); store(r, P { a: u16(4), b: u8(1) }) }
fn main() -> unit { match try_allocate_one<P>() { None => { unit }, Some(gr) => {
 let OneBacking { allocation, raw } = gr; let own = allocation; let s0 = into_slot<P>(raw); let d = lifetime_domain();
 let p = loan_read(d) { |z| initialize(s0, P { a: u16(5), b: u8(1) }, z) };
 loan_read(d) { |z| f(p, z) }; let q = loan_read(d) { |z| let r = ref_from_ptr(read, p, z); read(r) }; assert(q@a == u16(4));
 let e = loan_exclusive_read(d) { |z| destroy(p, z) }; let k = erase_slot<P>(e); deallocate(own, k); finalize_domain(d); unit }, } }
