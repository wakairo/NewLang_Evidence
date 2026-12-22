fn f(x: u8) -> u8 { if (u8(9) < x) { return u8(0); } else { unit }; x + u8(1) }
fn main() -> unit { let z = f(u8(3)); assert(z == u8(4)); unit }
