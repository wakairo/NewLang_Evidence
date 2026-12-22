fn g() -> i8 { i8(3) }
fn f(x: i8) -> i8 { g() + i8(1) }
fn main() -> unit { let q1 = f(i8(1)); assert(q1 == i8(4)); unit }
