struct T { a: LifetimeDomain, b: LifetimeDomain }
fn main() -> unit { let l = lifetime_domain(); let t = T { a: l, b: l }; unit }
