fn f(d: LifetimeDomain) -> LifetimeDomain { let z = lifetime_domain(); let g = match try_allocate_one<u16>() { None => { return { finalize_domain(z); d }; }, Some(p) => { p }, }; let OneBacking { allocation, raw } = g; deallocate(allocation, raw); finalize_domain(z); d }
fn main() -> unit { let e = f(lifetime_domain()); finalize_domain(e) }
