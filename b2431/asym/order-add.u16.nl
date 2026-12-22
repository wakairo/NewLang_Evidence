fn f(x: u16, y: u16) -> u16 { if (x < y) { x + u16(1) } else { u16(4) } }
fn main() -> unit { let q = f(u16(3), u16(9)); assert(q == u16(4)); unit }
