fn f(c: bool, x: u8) -> u8 { let d = if (c) { u8(3) } else { x }; u8(9) / d }
fn main() -> unit { let z = f(u8(1) < u8(2), u8(1)); unit }
