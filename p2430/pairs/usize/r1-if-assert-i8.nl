fn f(x: i8) -> i8 { let i = if (x < i8(9)) { x } else { i8(9) }; assert(i < i8(10)); i + i8(1) }
fn main() -> unit { let q1 = f(i8(3)); assert(q1 == i8(4)); let q2 = f(i8(100)); assert(q2 == i8(10)); unit }
