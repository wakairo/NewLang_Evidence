fn f(c: bool) -> i8 { let d = if (c) { i8(3) } else { i8(-3) }; i8(9) / d }
fn main() -> unit { let q0 = f(true); assert(q0 == i8(3)); let q1 = f(false); assert(q1 == i8(-3)); unit }
