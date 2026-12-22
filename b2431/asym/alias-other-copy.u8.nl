fn f(x: u8) -> u8 { let y = x; if (x < u8(9)) { y + u8(1) } else { u8(4) } }
fn main() -> unit { let q = f(u8(3)); assert(q == u8(4)); unit }
