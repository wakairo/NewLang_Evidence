fn f(c: bool) -> i8 { let i = if (c) { i8(3) } else { i8(4) }; i + i8(1) }
fn main() -> unit { let q1 = f(true); assert(q1 == i8(4)); unit }
