fn e(l: LifetimeDomain) -> LifetimeDomain { l }
fn ea(a: Allocation) -> Allocation { a }
fn main() -> unit { finalize_domain(match try_allocate_one<u16>() { None => { return unit; }, Some(p) => { let OneBacking { allocation, raw } = p; deallocate(allocation, raw); lifetime_domain() }, }) }
