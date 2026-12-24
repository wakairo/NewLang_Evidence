fn f(a: LifetimeDomain, b: LifetimeDomain, c: bool) -> LifetimeDomain { if (c) { finalize_domain(b); return a; } else { unit }; finalize_domain(a); b }
fn main() -> unit { let q = f(lifetime_domain(), lifetime_domain(), true); finalize_domain(q) }
