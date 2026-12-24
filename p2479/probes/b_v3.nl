fn put(g: OneBacking, life: LifetimeDomain) -> LifetimeDomain { let OneBacking { allocation, raw } = g; deallocate(allocation, raw); life }
fn main() -> unit { let g = match try_allocate_one<u16>() { None => { return unit; }, Some(p) => { p }, }; let d = lifetime_domain(); let l = put(g, d); finalize_domain(l) }
