struct P { a: i8, b: i8 }
fn f(x: i8) -> i8 { let p = P { a: i8(3), b: x }; p@a + i8(1) }
fn main() -> unit { let q0 = f(i8(1)); assert(q0 == i8(4)); unit }
