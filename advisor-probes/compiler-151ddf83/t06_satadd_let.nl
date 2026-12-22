fn sat(a: u8, b: u8) -> u8 { let room = u8(255) - b; if (a <= room) { a + b } else { u8(255) } }
fn main() -> unit { let z = sat(u8(200), u8(100)); assert(z == u8(255)); unit }
