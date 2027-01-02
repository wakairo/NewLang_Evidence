fn h(x: u8) -> u8 { assert(x <= u8(200)); x + u8(1) }
fn f(x: u8) -> u8 { x + u8(55) }
export(c) fn go(x: u8) -> u8 { h(x) }
export(c) fn ho(x: u8) -> u8 { f(x) }
fn main() -> unit { unit }
