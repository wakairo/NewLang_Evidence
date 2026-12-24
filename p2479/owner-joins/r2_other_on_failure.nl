fn f(d: LifetimeDomain) -> LifetimeDomain { let z = lifetime_domain(); let e = match try_allocate_one<u16>() { None => { finalize_domain(d); return z; }, Some(g) => { let OneBacking { allocation, raw } = g; deallocate(allocation, raw); unit }, }; finalize_domain(z); d }
fn main() -> unit { finalize_domain(f(lifetime_domain())) }
