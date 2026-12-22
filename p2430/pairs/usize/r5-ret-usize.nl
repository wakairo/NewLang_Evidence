fn g(x: usize) -> usize { if (x < usize(9)) { x } else { usize(9) } }
fn f(x: usize) -> usize { g(x) + usize(1) }
fn main() -> unit { let q1 = f(usize(3)); assert(q1 == usize(4)); let q2 = f(usize(100)); assert(q2 == usize(10)); unit }
