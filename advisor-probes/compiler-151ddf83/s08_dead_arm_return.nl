fn g(c: bool, x: u8) -> u8 { if (c) { return u8(0); } else { unit }; x }
fn f(c: bool, x: u8) -> u8 { g(c, x) + u8(1) }
fn main() -> unit { let z = f(u8(1) < u8(2), u8(255)); unit }
