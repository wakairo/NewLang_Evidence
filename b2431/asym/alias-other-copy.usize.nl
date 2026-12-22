fn f(x: usize) -> usize { let y = x; if (x < usize(9)) { y + usize(1) } else { usize(4) } }
fn main() -> unit { let q = f(usize(3)); assert(q == usize(4)); unit }
