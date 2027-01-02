fn half(a: u8) -> u8 { a / u8(2) }
fn plus(a: u8, b: u8) -> u8 { a + b }
export(c) fn go(a: u8, b: u8) -> u8 { let x = plus(half(a), half(b)); assert(x > u8(3)); plus(x, x) }
