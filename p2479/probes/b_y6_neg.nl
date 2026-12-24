fn f(d: LifetimeDomain, e: LifetimeDomain) -> LifetimeDomain { let g = match try_allocate_one<u16>() { None => { return d; }, Some(p) => { p }, }; let OneBacking { allocation, raw } = g; deallocate(allocation, raw); finalize_domain(e); d }
fn main() -> unit { let e = f(lifetime_domain(), lifetime_domain()); finalize_domain(e) }
