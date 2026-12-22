fn f(x: usize) -> usize { if (usize(0) < x) { if (x < usize(9)) { let d = x + usize(1); usize(16) / d } else { usize(1) } } else { usize(0) } }
fn main() -> unit { let q0 = f(usize(3)); assert(q0 == usize(4)); unit }
