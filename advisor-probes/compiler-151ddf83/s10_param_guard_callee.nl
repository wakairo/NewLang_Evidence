fn g(x: u8) -> u8 { x + u8(1) }
fn f(x: u8) -> u8 { if (x < u8(9)) { g(x) } else { u8(0) } }
fn main() -> unit { let z = f(u8(3)); unit }
