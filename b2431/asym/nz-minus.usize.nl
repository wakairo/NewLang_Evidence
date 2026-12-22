fn f(x: usize) -> usize { if (x > usize(2) && x < usize(9)) { let d = x - usize(2); usize(4) / d } else { usize(4) } }
fn main() -> unit { let q = f(usize(3)); assert(q == usize(4)); unit }
