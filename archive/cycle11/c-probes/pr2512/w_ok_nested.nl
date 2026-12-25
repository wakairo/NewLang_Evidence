struct P { a: u8, b: u8 }
fn f(x: u8, y: u8, c: bool) -> u8 { let p = P{a: x, b: y}; if (p@a < u8(5)) { u8(250) + p@a } else { u8(0) } }
fn main() -> unit { unit }
