fn f(a: u8, b: u8, c: u8, d: u8) -> u8 { assert(a < u8(9)); assert(b < u8(9)); assert(c < u8(9)); assert(d < u8(9)); { a + b } * { c + d } }
fn main() -> unit { let x = f(u8(1), u8(2), u8(3), u8(4)); assert(x == u8(21)) }
