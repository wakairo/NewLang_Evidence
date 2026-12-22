fn f(c: bool) -> u8 { let i = if (c) { u8(3) } else { u8(4) }; i + u8(1) }
fn main() -> unit { let q1 = f(true); assert(q1 == u8(4)); unit }
