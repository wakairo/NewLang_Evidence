struct P { a: i32, b: i32 }
fn f(x: i32) -> i32 { let p = P { a: i32(3), b: x }; p@a + i32(1) }
fn main() -> unit { let q0 = f(i32(1)); assert(q0 == i32(4)); unit }
