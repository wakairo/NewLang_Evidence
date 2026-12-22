fn f(x: i8) -> i8 { if (x > i8(0) && x < i8(9)) { let d = x + i8(1); assert(d != i8(0)); let a = i8(16) / d; a } else { i8(4) } }
fn main() -> unit { let q = f(i8(3)); assert(q == i8(4)); unit }
