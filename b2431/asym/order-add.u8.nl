fn f(x: u8, y: u8) -> u8 { if (x < y) { x + u8(1) } else { u8(4) } }
fn main() -> unit { let q = f(u8(3), u8(9)); assert(q == u8(4)); unit }
