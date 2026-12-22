fn f(x: i32) -> i32 { let i = if (x < i32(9)) { i32(1) } else { i32(9) }; i32(9) / i }
fn main() -> unit { let q1 = f(i32(1)); assert(q1 == i32(9)); unit }
