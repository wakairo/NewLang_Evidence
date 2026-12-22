struct P { a: u16, b: u16 }
struct Q { p: P, c: u16 }
sum S { A, B(u16) }
fn same(x: u16) -> u16 { x }
fn konst() -> u16 { u16(9) }
fn clamp(x: u16) -> u16 { if (x < u16(9)) { x } else { u16(9) } }
fn small(x: u16) -> bool { x < u16(9) }
fn f(x: u16, y: u16) -> u8 { let p = P { a: x, b: u16(9) }; assert(p@a < u16(10)); loan_write(p) { |r| store(r, P { a: y, b: u16(9) }) }; let v = p@a; u8(v) }
fn main() -> unit { unit }
