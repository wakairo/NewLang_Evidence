struct T { a: LifetimeDomain, b: LifetimeDomain, p: ptr<u16>, o: Allocation }
fn end(t: T) -> unit { let T { a, b, p, o } = t; let e = loan_exclusive_read(a) { |x| destroy(p, x) }; deallocate(o, erase_slot<u16>(e)); finalize_domain(a); finalize_domain(b) }
fn main() -> unit { match try_allocate_one<u16>() { None => { unit }, Some(g) => { let OneBacking { allocation, raw } = g; let l = lifetime_domain(); let sl = into_slot<u16>(raw); let p = loan_read(l) { |s| initialize(sl, u16(3), s) }; end(T { a: l, b: lifetime_domain(), p: p, o: allocation }) }, } }
