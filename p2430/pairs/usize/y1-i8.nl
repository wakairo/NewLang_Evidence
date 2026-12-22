fn f(x: i8) -> i8 { if (i8(0) < x) { if (x < i8(9)) { let d = x + i8(1); i8(16) / d } else { i8(1) } } else { i8(0) } }
fn main() -> unit { let q0 = f(i8(3)); assert(q0 == i8(4)); unit }
