fn f(d: LifetimeDomain) -> LifetimeDomain { let e = match try_allocate_one<u16>() { None => { finalize_domain(d); return lifetime_domain(); }, Some(g) => { let OneBacking { allocation, raw } = g; deallocate(allocation, raw); unit }, }; d }
fn main() -> unit { finalize_domain(f(lifetime_domain())) }
