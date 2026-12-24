fn e(l: LifetimeDomain) -> LifetimeDomain { l }
fn main() -> unit { finalize_domain(e(lifetime_domain())) }
