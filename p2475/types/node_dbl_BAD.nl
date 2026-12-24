struct N { a: u16, n: Option<ptr<N>> }
fn rel(d: LifetimeDomain, p: ptr<N>, own: Allocation) -> unit { let e = loan_exclusive_read(d) { |z| destroy(p, z) }; let k = erase_slot<N>(e); deallocate(own, k); finalize_domain(d) }
fn main() -> unit { match try_allocate_one<N>() { None => { unit }, Some(gr) => {
 let OneBacking { allocation, raw } = gr; let own = allocation; let s0 = into_slot<N>(raw); let d = lifetime_domain();
 let p = loan_read(d) { |z| initialize(s0, N { a: u16(4), n: Option<ptr<N>>::None }, z) };
 rel(d, p, own);
 let e = loan_exclusive_read(d) { |z| destroy(p, z) }; let k = erase_slot<N>(e); deallocate(own, k); finalize_domain(d); unit }, } }
