fn f(d: LifetimeDomain) -> LifetimeDomain { match try_allocate_one<u16>() { None => { d }, Some(g) => { let OneBacking { allocation, raw } = g; deallocate(allocation, raw); d }, } }
fn main() -> unit { finalize_domain(f(lifetime_domain())) }
