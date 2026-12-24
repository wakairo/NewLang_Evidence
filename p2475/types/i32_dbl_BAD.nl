fn rel(d: LifetimeDomain, p: ptr<i32>, own: Allocation) -> unit { let e = loan_exclusive_read(d) { |z| destroy(p, z) }; let k = erase_slot<i32>(e); deallocate(own, k); finalize_domain(d) }
fn main() -> unit { match try_allocate_one<i32>() { None => { unit }, Some(gr) => {
 let OneBacking { allocation, raw } = gr; let own = allocation; let s0 = into_slot<i32>(raw); let d = lifetime_domain();
 let p = loan_read(d) { |z| initialize(s0, i32(4), z) };
 rel(d, p, own);
 let e = loan_exclusive_read(d) { |z| destroy(p, z) }; let k = erase_slot<i32>(e); deallocate(own, k); finalize_domain(d); unit }, } }
