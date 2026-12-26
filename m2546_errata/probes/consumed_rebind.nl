struct R { d: LifetimeDomain }
fn main() -> unit { let d = lifetime_domain(); let d = finalize_domain(d); unit }
