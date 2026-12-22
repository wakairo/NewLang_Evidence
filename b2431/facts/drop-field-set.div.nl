struct P { a: u8, b: u8 }
struct Q { p: P, c: u8 }
sum S { A, B(u8) }
fn same(x: u8) -> u8 { x }
fn konst() -> u8 { u8(9) }
fn clamp(x: u8) -> u8 { if (x >= u8(1) && x < u8(9)) { x } else { u8(9) } }
fn small(x: u8) -> bool { x >= u8(1) && x < u8(9) }
fn f(x: u8, y: u8) -> u8 { let p = P { a: x, b: u8(9) }; assert(p@a >= u8(1)); assert(p@a < u8(10)); loan_write(p) { |r| store(r, P { a: y, b: u8(9) }) }; let v = p@a; u8(18) / v }
fn main() -> unit { unit }
