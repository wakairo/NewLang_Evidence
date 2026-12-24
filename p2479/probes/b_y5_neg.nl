fn f(d: LifetimeDomain) -> LifetimeDomain { finalize_domain(d); let g = match try_allocate_one<u16>() { None => { return d; }, Some(p) => { p }, }; let OneBacking { allocation, raw } = g; deallocate(allocation, raw); lifetime_domain() }
fn main() -> unit { let e = f(lifetime_domain()); finalize_domain(e) }
