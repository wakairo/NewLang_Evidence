fn grabd(d: LifetimeDomain) -> LifetimeDomain { let OneBacking { allocation, raw } = match try_allocate_one<u16>() { None => { return d; }, Some(p) => { p }, }; deallocate(allocation, raw); d }
fn main() -> unit { finalize_domain(grabd(lifetime_domain())) }
