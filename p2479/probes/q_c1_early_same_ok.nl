fn f(l: LifetimeDomain, c: bool) -> LifetimeDomain { if (c) { return l; } else { unit }; l }
fn main() -> unit { let a = f(lifetime_domain(), true); let b = f(a, false); finalize_domain(b) }
