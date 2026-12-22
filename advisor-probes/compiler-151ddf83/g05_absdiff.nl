fn d(a: u8, b: u8) -> u8 { if (a < b) { b - a } else { a - b } }
fn main() -> unit { let z = d(u8(3), u8(200)); assert(z == u8(197)); unit }
