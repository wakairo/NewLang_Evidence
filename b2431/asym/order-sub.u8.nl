fn f(x: u8, y: u8) -> u8 { if (x <= y) { y - x } else { u8(4) } }
fn main() -> unit { let q = f(u8(3), u8(7)); assert(q == u8(4)); unit }
