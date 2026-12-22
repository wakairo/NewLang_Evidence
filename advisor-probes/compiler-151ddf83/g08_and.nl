fn f(x: u8, y: u8) -> u8 { if (x < u8(9) && y < u8(9)) { x + y } else { u8(0) } }
fn main() -> unit { let z = f(u8(3), u8(4)); assert(z == u8(7)); unit }
