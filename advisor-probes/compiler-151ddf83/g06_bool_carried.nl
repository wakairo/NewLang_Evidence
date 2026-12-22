fn f(x: u8) -> u8 { let ok = x < u8(9); if (ok) { x + u8(1) } else { u8(0) } }
fn main() -> unit { let z = f(u8(3)); assert(z == u8(4)); unit }
