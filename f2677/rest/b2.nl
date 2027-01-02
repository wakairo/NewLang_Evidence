export(c) fn go(x: u8, y: u8) -> u8 { loop (i = u8(0), j = u8(1)) { if (i < u8(3)) { let p = j + x; continue(i + u8(1), y + u8(1)); } else { break j; } } }
fn main() -> unit { unit }
