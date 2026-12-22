fn f(x: usize, y: usize) -> usize { if (x <= y) { y - x } else { usize(4) } }
fn main() -> unit { let q = f(usize(3), usize(7)); assert(q == usize(4)); unit }
