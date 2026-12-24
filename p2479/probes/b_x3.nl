fn f(d: LifetimeDomain) -> LifetimeDomain { match try_allocate_one<u16>() { None => { d }, Some(p) => { let OneBacking { allocation, raw } = p; deallocate(allocation, raw); d }, } }
fn main() -> unit { let e = f(lifetime_domain()); finalize_domain(e) }
