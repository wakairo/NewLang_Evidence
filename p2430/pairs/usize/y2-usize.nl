struct P { a: usize, b: usize }
fn f(x: usize) -> usize { let p = P { a: x, b: x }; if (p@a < usize(9)) { p@a + usize(1) } else { usize(0) } }
fn main() -> unit { let q0 = f(usize(3)); assert(q0 == usize(4)); unit }
