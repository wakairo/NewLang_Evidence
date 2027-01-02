fn low(x: u8) -> u8 { x }
export(c) fn go(a: u8) -> u8 { let y = low(a); y + u8(100) }
