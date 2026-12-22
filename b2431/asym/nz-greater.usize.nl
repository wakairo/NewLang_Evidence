fn f(x: usize) -> usize { if (x > usize(2)) { usize(12) / x } else { usize(4) } }
fn main() -> unit { let q = f(usize(3)); assert(q == usize(4)); unit }
