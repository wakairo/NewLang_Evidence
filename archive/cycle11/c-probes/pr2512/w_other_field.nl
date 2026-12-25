struct P { a: u8, b: u8 }
fn f(x: u8, y: u8, c: bool) -> u8 { let p = P{a: x, b: y}; assert(p@a < u8(5)); if (p@a < u8(9)) { u8(250) + p@b } else { u8(250) + p@b } }
fn main() -> unit { unit }
