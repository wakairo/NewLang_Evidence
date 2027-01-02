struct P { a: u8, b: u8 }
fn mk(a: u8) -> Option<u8> { if (a < u8(4)) { Option<u8>::None } else { Option<u8>::Some(a) } }
export(c) fn go(x: u8) -> u8 { let p = P { a: x, b: x }; p@a + { match mk(x) { None => { x }, Some(l) => { l }, } } }
export(c) fn g2(x: u8) -> u8 { let p = P { a: x, b: x }; p@a + p@b }
fn main() -> unit { unit }
