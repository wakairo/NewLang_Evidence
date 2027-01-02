fn low(x: u8) -> u8 { x + u8(155) }
export(c) fn go(x: u8) -> u8 { if (x < u8(8) && low(x) > u8(1)) { u8(1) } else { u8(0) } }
fn main() -> unit { unit }
