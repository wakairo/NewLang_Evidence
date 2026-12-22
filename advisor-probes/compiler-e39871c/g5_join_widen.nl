fn f(x: u8, c: bool) -> u32 { let i = if (c) { u32(x) } else { u32(7) }; i + u32(1) }
fn main() -> unit { let z = f(u8(4), true); assert(z == u32(5)); unit }
