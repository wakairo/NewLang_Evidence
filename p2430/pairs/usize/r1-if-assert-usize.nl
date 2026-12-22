fn f(x: usize) -> usize { let i = if (x < usize(9)) { x } else { usize(9) }; assert(i < usize(10)); i + usize(1) }
fn main() -> unit { let q1 = f(usize(3)); assert(q1 == usize(4)); let q2 = f(usize(100)); assert(q2 == usize(10)); unit }
