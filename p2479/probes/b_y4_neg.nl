fn f(d: LifetimeDomain) -> LifetimeDomain { let g = match try_allocate_one<u16>() { None => { return d; }, Some(p) => { p }, }; finalize_domain(d); let OneBacking { allocation, raw } = g; deallocate(allocation, raw); d }
fn main() -> unit { let e = f(lifetime_domain()); finalize_domain(e) }
