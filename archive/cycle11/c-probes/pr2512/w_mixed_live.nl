struct P { a: u8, b: u8 }
fn f(x: u8, y: u8, c: bool) -> u8 { let p = P{a: x, b: y}; let v = if (c) { p@a } else { p@b }; assert(p@a < u8(5)); if (v < u8(9)) { u8(0) } else { u8(250) + v } }
fn main() -> unit { unit }
