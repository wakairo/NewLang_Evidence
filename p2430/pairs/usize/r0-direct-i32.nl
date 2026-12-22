fn f(x: i32) -> i32 { if (x < i32(9)) { x + i32(1) } else { i32(9) + i32(1) } }
fn main() -> unit { let q1 = f(i32(3)); assert(q1 == i32(4)); let q2 = f(i32(100)); assert(q2 == i32(10)); unit }
