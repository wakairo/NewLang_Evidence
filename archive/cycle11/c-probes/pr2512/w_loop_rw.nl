struct P { a: u8, b: u8 }
fn f(x: u8, y: u8, c: bool) -> u8 { let p = P{a: u8(0), b: y}; assert(p@a < u8(5)); loop (i = u8(0)) { if (i < u8(3)) { loan_write(p@a) { |z| store(z, y) }; continue(i + u8(1)); } else { break unit; } }; if (p@a < u8(9)) { u8(0) } else { u8(250) + p@a } }
fn main() -> unit { unit }
