fn f(x: u16, y: u16) -> u16 { if (x <= y) { y - x } else { u16(4) } }
fn main() -> unit { let q = f(u16(3), u16(7)); assert(q == u16(4)); unit }
