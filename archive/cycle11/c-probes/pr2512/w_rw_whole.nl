struct P { a: u8, b: u8 }
fn f(x: u8, y: u8, c: bool) -> u8 { let p = P{a: x, b: y}; assert(p@a < u8(5)); loan_write(p) { |z| store(z, P{a: y, b: x}) }; if (p@a < u8(9)) { u8(0) } else { u8(250) + p@a } }
fn main() -> unit { unit }
