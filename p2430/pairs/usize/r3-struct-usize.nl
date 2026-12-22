struct P { a: usize, b: usize }
fn f(x: usize) -> usize { if (x < usize(9)) { let p = P { a: x, b: usize(0) }; p@a + usize(1) } else { usize(10) } }
fn main() -> unit { let q1 = f(usize(3)); assert(q1 == usize(4)); let q2 = f(usize(100)); assert(q2 == usize(10)); unit }
