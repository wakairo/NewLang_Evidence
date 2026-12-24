struct N { a: u16, n: Option<ptr<N>> }
fn f(p: ptr<N>, s: ref<read,LifetimeDomain>) -> unit { let r = ref_from_ptr(write, p, s); store(r, N { a: u16(4), n: Option<ptr<N>>::None }) }
fn main() -> unit { match try_allocate_one<N>() { None => { unit }, Some(gr) => {
 let OneBacking { allocation, raw } = gr; let own = allocation; let s0 = into_slot<N>(raw); let d = lifetime_domain();
 let p = loan_read(d) { |z| initialize(s0, N { a: u16(5), n: Option<ptr<N>>::None }, z) };
 loan_read(d) { |z| f(p, z) }; let q = loan_read(d) { |z| let r = ref_from_ptr(read, p, z); read(r) }; assert(q@a == u16(4));
 let e = loan_exclusive_read(d) { |z| destroy(p, z) }; let k = erase_slot<N>(e); deallocate(own, k); finalize_domain(d); unit }, } }
