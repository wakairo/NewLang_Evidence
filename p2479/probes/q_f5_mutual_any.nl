struct P { p: ptr<Q>, a: Allocation }
struct Q { p: ptr<P>, a: Allocation }
fn g(p: P, q: Q) -> P { let Q { p, a } = q; p }
fn main() -> unit { unit }
