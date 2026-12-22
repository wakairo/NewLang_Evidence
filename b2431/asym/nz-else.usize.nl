fn f(x: usize) -> usize { if (x == usize(0)) { usize(4) } else { let a = usize(12) / x; a } }
fn main() -> unit { let q = f(usize(3)); assert(q == usize(4)); unit }
