struct P { a: u8, b: u8 }
fn f(x: u8) -> u8 { if (x < u8(9)) { let p = P { a: x, b: u8(255) }; p@b + u8(1) } else { u8(10) } }
fn main() -> unit {  unit }
