struct T { a: LifetimeDomain, b: LifetimeDomain }
fn sw(t: T) -> T { let T { a, b } = t; T { a: b, b: a } }
fn main() -> unit { let T { a, b } = sw(T { a: lifetime_domain(), b: lifetime_domain() }); finalize_domain(a); finalize_domain(b) }
