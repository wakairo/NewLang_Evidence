fn g() -> i32 { i32(3) }
fn f(x: i32) -> i32 { g() + i32(1) }
fn main() -> unit { let q1 = f(i32(1)); assert(q1 == i32(4)); unit }
