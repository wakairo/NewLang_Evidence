fn f(x: u8) -> u8 { let i = if (x < u8(10)) { x } else { u8(9) }; let j = i * u8(10); j + i }
fn main() -> unit { let z = f(u8(57)); assert(z == u8(99)); unit }
