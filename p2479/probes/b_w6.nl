fn e(l: LifetimeDomain) -> LifetimeDomain { l }
fn ea(a: Allocation) -> Allocation { a }
fn main() -> unit { let x = true; finalize_domain(if (x) { lifetime_domain() } else { lifetime_domain() }) }
