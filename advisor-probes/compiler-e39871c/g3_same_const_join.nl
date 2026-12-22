fn f(c: bool) -> u8 { let i = if (c) { u8(3) } else { u8(3) }; i + u8(1) }
fn main() -> unit { let z = f(true); assert(z == u8(4)); unit }
