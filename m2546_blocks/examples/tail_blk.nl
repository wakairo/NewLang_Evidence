fn f(a: u8) -> u8 { assert(a < u8(9)); { a + a } + a }
fn main() -> unit { let x = f(u8(2)); assert(x == u8(6)) }
