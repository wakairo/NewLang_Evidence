fn f(x: usize) -> usize { if (x > usize(0) && x < usize(9)) { let d = x + usize(1); assert(d != usize(0)); let a = usize(16) / d; a } else { usize(4) } }
fn main() -> unit { let q = f(usize(3)); assert(q == usize(4)); unit }
