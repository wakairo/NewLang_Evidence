fn e(l: LifetimeDomain) -> LifetimeDomain { l }
fn ea(a: Allocation) -> Allocation { a }
fn main() -> unit { finalize_domain({ let d = lifetime_domain(); d }) }
