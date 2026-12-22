fn sat(a: u8, b: u8) -> u8 { let room = u8(255) - b; if (a <= room) { let left = room - a; u8(255) - left } else { u8(255) } }
fn main() -> unit { let z = sat(u8(200), u8(20)); assert(z == u8(220)); unit }
