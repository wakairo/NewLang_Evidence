fn f(l: LifetimeDomain) -> LifetimeDomain { l }
fn main() -> unit { let l = f(f(lifetime_domain())); finalize_domain(l) }
