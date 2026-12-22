fn f(x: usize) -> usize { let d = if (x > usize(0)) { x } else { return usize(4); }; usize(12) / d }
fn main() -> unit { let q = f(usize(3)); assert(q == usize(4)); unit }
