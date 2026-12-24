fn e(l: LifetimeDomain) -> LifetimeDomain { l }
fn main() -> unit { let g = match try_allocate_one<u16>() { None => { return unit; }, Some(p) => { p }, }; let OneBacking { allocation, raw } = g; deallocate(allocation, raw); finalize_domain(e(lifetime_domain())) }
