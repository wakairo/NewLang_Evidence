fn f(x: u8, c: bool) -> u8 { if (x < u8(9)) { let i = if (c) { x } else { x }; i + u8(1) } else { u8(0) } }
fn main() -> unit { let z = f(u8(4), true); assert(z == u8(5)); unit }
