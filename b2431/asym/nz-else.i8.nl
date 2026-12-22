fn f(x: i8) -> i8 { if (x == i8(0)) { i8(4) } else { let a = i8(12) / x; a } }
fn main() -> unit { let q = f(i8(3)); assert(q == i8(4)); unit }
