fn g(a: u8) -> u8 { a }
fn main() -> unit { let a = u8(1); let x = g({ a + a } + a); assert(x == u8(3)) }
