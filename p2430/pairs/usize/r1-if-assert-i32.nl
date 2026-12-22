fn f(x: i32) -> i32 { let i = if (x < i32(9)) { x } else { i32(9) }; assert(i < i32(10)); i + i32(1) }
fn main() -> unit { let q1 = f(i32(3)); assert(q1 == i32(4)); let q2 = f(i32(100)); assert(q2 == i32(10)); unit }
