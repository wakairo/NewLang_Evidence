fn f(c: bool) -> i8 { let d = if (c) { i8(3) } else { i8(-3) }; i8(9) / d }
fn main() -> unit { let q = f(true); assert(q == i8(3)); unit }
