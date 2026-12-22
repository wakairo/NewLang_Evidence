fn f(x: usize) -> usize { if (x < usize(9)) { let a = x + usize(1); a + usize(1) } else { usize(10) } }
fn main() -> unit { let q0 = f(usize(3)); assert(q0 == usize(5)); unit }
