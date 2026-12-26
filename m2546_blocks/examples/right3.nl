fn f(a: u8, b: u8, c: u8) -> u8 { assert(a < u8(50)); assert(b < u8(50)); assert(c < u8(50)); a + { b + c } }
fn main() -> unit { let x = f(u8(1), u8(2), u8(3)); assert(x == u8(6)) }
