fn f(c: bool) -> u16 { let a = u16(3); let i = if (c) { a } else { a }; i + u16(1) }
fn main() -> unit { let q1 = f(true); assert(q1 == u16(4)); unit }
