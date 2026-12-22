fn f(x: u32) -> u8 { let i = if (x < u32(255)) { x } else { u32(255) }; u8(i) }
fn main() -> unit { let z = f(u32(900)); assert(z == u8(255)); unit }
