struct P { a: u8, b: u8 }
fn f(x: u8, y: u8, c: bool) -> u8 { let p = P{a: x, b: y}; assert(p@a < u8(5)); assert(p@b < u8(5)); if (c) { loan_write(p@a) { |z| store(z, y) }; unit } else { loan_write(p@a) { |z| store(z, x) }; }; if (p@a < u8(9)) { u8(0) } else { u8(250) + p@a } }
fn main() -> unit { unit }
