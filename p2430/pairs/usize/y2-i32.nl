struct P { a: i32, b: i32 }
fn f(x: i32) -> i32 { let p = P { a: x, b: x }; if (p@a < i32(9)) { p@a + i32(1) } else { i32(0) } }
fn main() -> unit { let q0 = f(i32(3)); assert(q0 == i32(4)); unit }
