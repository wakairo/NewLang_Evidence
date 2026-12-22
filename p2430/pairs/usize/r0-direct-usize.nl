fn f(x: usize) -> usize { if (x < usize(9)) { x + usize(1) } else { usize(9) + usize(1) } }
fn main() -> unit { let q1 = f(usize(3)); assert(q1 == usize(4)); let q2 = f(usize(100)); assert(q2 == usize(10)); unit }
