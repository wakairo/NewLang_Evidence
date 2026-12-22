fn f(c: bool) -> i8 { let a = i8(3); let i = if (c) { a } else { a }; i + i8(1) }
fn main() -> unit { let q1 = f(true); assert(q1 == i8(4)); unit }
