fn f(d: LifetimeDomain, e: LifetimeDomain) -> LifetimeDomain { let g = match try_allocate_one<u16>() { None => { return { finalize_domain(e); d }; }, Some(p) => { p }, }; let OneBacking { allocation, raw } = g; deallocate(allocation, raw); finalize_domain(d); e }
fn main() -> unit { let e = f(lifetime_domain(), lifetime_domain()); finalize_domain(e) }
