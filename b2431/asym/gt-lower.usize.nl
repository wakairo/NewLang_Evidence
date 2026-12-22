fn f(x: usize) -> usize { if (x != usize(0)) { if (x > usize(0)) { let a = x - usize(1); a } else { usize(4) } } else { usize(4) } }
fn main() -> unit { let q = f(usize(5)); assert(q == usize(4)); unit }
