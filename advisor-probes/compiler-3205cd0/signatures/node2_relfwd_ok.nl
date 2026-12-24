struct T { a: u16, next: Option<ptr<T>>, prev: Option<ptr<T>> }
fn rel(d: LifetimeDomain, p: ptr<T>, own: Allocation) -> unit { let e = loan_exclusive_read(d) { |z| destroy(p, z) }; let k = erase_slot<T>(e); deallocate(own, k); finalize_domain(d) }
fn rel2(own: Allocation, p: ptr<T>, d: LifetimeDomain) -> unit { rel(d, p, own) }
fn main() -> unit { match try_allocate_one<T>() { None => { unit }, Some(gr) => {
 let OneBacking { allocation, raw } = gr; let own = allocation; let s0 = into_slot<T>(raw); let d = lifetime_domain();
 let p = loan_read(d) { |z| initialize(s0, T { a: u16(4), next: Option<ptr<T>>::None, prev: Option<ptr<T>>::None }, z) };
 
 rel2(own, p, d) }, } }
