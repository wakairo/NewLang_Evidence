fn small(x: u8) -> bool { x < u8(9) }
fn f(x: u8) -> u8 { if (small(x)) { x + u8(1) } else { u8(0) } }
fn main() -> unit { let z = f(u8(3)); assert(z == u8(4)); unit }
