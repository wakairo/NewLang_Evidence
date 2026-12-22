struct P { a: usize, b: usize }
fn f(x: usize) -> usize { let p = P { a: usize(3), b: x }; p@a + usize(1) }
fn main() -> unit { let q0 = f(usize(1)); assert(q0 == usize(4)); unit }
