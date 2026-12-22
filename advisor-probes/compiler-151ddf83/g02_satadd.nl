fn sat(a: u8, b: u8) -> u8 { if (a <= u8(255) - b) { a + b } else { u8(255) } }
fn main() -> unit { let z = sat(u8(200), u8(100)); assert(z == u8(255)); unit }
