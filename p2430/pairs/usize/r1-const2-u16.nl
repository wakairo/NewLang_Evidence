fn f(c: bool) -> u16 { let i = if (c) { u16(3) } else { u16(4) }; i + u16(1) }
fn main() -> unit { let q1 = f(true); assert(q1 == u16(4)); unit }
