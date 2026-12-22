fn f(x: i8) -> i8 { if (x < i8(9)) { let a = x + i8(1); a + i8(1) } else { i8(10) } }
fn main() -> unit { let q0 = f(i8(3)); assert(q0 == i8(5)); unit }
