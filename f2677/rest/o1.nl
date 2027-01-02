fn low(x: u8) -> u8 { assert(x < u8(200)); x + u8(1) }
export(c) fn go(x: u8) -> u8 { low(x % u8(9)) }
fn main() -> unit { unit }
