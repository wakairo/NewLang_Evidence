fn rel(d: LifetimeDomain, p: ptr<bool>, own: Allocation) -> unit { let e = loan_exclusive_read(d) { |z| destroy(p, z) }; let k = erase_slot<bool>(e); deallocate(own, k); finalize_domain(d) }
fn main() -> unit { match try_allocate_one<bool>() { None => { unit }, Some(gr) => {
 let OneBacking { allocation, raw } = gr; let own = allocation; let s0 = into_slot<bool>(raw); let d = lifetime_domain();
 let p = loan_read(d) { |z| initialize(s0, true, z) };
 rel(d, p, own);
 let e = loan_exclusive_read(d) { |z| destroy(p, z) }; let k = erase_slot<bool>(e); deallocate(own, k); finalize_domain(d); unit }, } }
