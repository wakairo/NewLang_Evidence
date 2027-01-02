fn f(x: u8) -> u8 { x + u8(100) }
fn g(x: u8) -> u8 { x + u8(100) }
export(c) fn go(x: u8) -> u8 { f(x) }
export(c) fn ho(x: u8) -> u8 { g(x) }
fn main() -> unit { unit }
