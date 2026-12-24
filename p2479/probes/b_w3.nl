fn e(l: LifetimeDomain) -> LifetimeDomain { l }
fn ea(a: Allocation) -> Allocation { a }
fn main() -> unit { finalize_domain(e(e(lifetime_domain()))) }
