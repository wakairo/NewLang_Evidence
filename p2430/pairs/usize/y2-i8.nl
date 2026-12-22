struct P { a: i8, b: i8 }
fn f(x: i8) -> i8 { let p = P { a: x, b: x }; if (p@a < i8(9)) { p@a + i8(1) } else { i8(0) } }
fn main() -> unit { let q0 = f(i8(3)); assert(q0 == i8(4)); unit }
