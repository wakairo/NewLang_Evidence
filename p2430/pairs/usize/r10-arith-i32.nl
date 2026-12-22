fn f(x: i32) -> i32 { if (x < i32(9)) { let a = x + i32(1); a + i32(1) } else { i32(10) } }
fn main() -> unit { let q0 = f(i32(3)); assert(q0 == i32(5)); unit }
