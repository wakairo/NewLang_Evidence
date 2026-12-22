fn f(x: u8) -> u8 { let i = if (x < u8(9)) { x } else { u8(9) }; i + u8(1) }
fn main() -> unit { let z = f(u8(200)); assert(z == u8(10)); unit }
