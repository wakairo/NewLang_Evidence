fn e(l: LifetimeDomain) -> LifetimeDomain { l }
fn ea(a: Allocation) -> Allocation { a }
fn main() -> unit { match try_allocate_one<u16>() { None => { return unit; }, Some(p) => { p }, }; unit }
