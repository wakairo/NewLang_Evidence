fn f(c: bool) -> u8 { let a = u8(3); let i = if (c) { a } else { a }; i + u8(1) }
fn main() -> unit { let q1 = f(true); assert(q1 == u8(4)); unit }
