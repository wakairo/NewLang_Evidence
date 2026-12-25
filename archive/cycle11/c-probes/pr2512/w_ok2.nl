struct P { a: u8, b: u8 }
fn f(x: u8, y: u8, c: bool) -> u8 { let p = P{a: x, b: y}; assert(p@a < u8(5)); let q = p@a; loan_write(p@a) { |z| store(z, y) }; u8(250) + q }
fn main() -> unit { unit }
