fn f(x: usize, y: usize) -> usize { if (x < y) { x + usize(1) } else { usize(4) } }
fn main() -> unit { let q = f(usize(3), usize(9)); assert(q == usize(4)); unit }
