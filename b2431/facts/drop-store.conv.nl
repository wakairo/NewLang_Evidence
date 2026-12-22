struct P { a: u16, b: u16 }
struct Q { p: P, c: u16 }
sum S { A, B(u16) }
fn same(x: u16) -> u16 { x }
fn konst() -> u16 { u16(9) }
fn clamp(x: u16) -> u16 { if (x < u16(9)) { x } else { u16(9) } }
fn small(x: u16) -> bool { x < u16(9) }
fn f(x: u16, y: u16) -> u8 { let v = if (x < u16(9)) { x } else { u16(9) }; assert(v < u16(10)); loan_write(v) { |r| store(r, x) }; u8(v) }
fn main() -> unit { unit }
