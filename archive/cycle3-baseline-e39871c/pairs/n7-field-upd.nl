struct P { a: u8, b: u8 }
fn f(x: u8, y: u8) -> u8 { if (x < u8(9)) { let p = P { a: x, b: u8(0) }; loan_write(p@a) { |r| store(r, y) }; p@a + u8(1) } else { u8(10) } }
fn main() -> unit {  unit }
