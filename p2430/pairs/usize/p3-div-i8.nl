fn f(x: i8) -> i8 { let i = if (x < i8(9)) { i8(1) } else { i8(9) }; i8(9) / i }
fn main() -> unit { let q1 = f(i8(1)); assert(q1 == i8(9)); unit }
