fn put(g: OneBacking, life: LifetimeDomain) -> LifetimeDomain { let OneBacking { allocation, raw } = g; deallocate(allocation, raw); life }
fn main() -> unit { let g = match try_allocate_one<u16>() { None => { return unit; }, Some(p) => { p }, }; let l = put(g, lifetime_domain()); finalize_domain(l) }
