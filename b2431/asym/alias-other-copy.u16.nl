fn f(x: u16) -> u16 { let y = x; if (x < u16(9)) { y + u16(1) } else { u16(4) } }
fn main() -> unit { let q = f(u16(3)); assert(q == u16(4)); unit }
