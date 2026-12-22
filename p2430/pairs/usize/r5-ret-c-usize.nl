fn g() -> usize { usize(3) }
fn f(x: usize) -> usize { g() + usize(1) }
fn main() -> unit { let q1 = f(usize(1)); assert(q1 == usize(4)); unit }
