fn f(x: usize) -> usize { let d = if (x == usize(0)) { usize(1) } else { x }; usize(12) / d }
fn main() -> unit { let q = f(usize(3)); assert(q == usize(4)); unit }
