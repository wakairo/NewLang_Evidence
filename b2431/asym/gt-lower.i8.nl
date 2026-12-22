fn f(x: i8) -> i8 { if (x != i8(0)) { if (x > i8(0)) { let a = x - i8(1); a } else { i8(4) } } else { i8(4) } }
fn main() -> unit { let q = f(i8(5)); assert(q == i8(4)); unit }
