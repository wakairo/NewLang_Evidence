fn sign(n: usize) -> usize { if (n == usize(0)) { usize(0) } else { if (n < usize(10)) { usize(1) } else { usize(2) } } }
fn main() -> unit { let x = sign(usize(3)); assert(x == usize(1)); unit }
