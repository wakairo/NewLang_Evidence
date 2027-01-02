struct P { a: u8, b: u8 }
fn go(x: u8, y: u8) -> u8 { let p = P { a: x, b: y }; p@a / p@b }
fn main() -> unit { unit }
