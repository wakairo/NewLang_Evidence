struct P { a: u8, b: u8 }
struct Q { p: P, c: u8 }
sum S { A, B(u8) }
fn same(x: u8) -> u8 { x }
fn konst() -> u8 { u8(9) }
fn clamp(x: u8) -> u8 { if (x >= u8(1) && x < u8(9)) { x } else { u8(9) } }
fn small(x: u8) -> bool { x >= u8(1) && x < u8(9) }
fn f(x: u8, y: u8) -> u8 { let z = x; let v = if (x >= u8(1) && x < u8(9)) { x } else { u8(9) }; loan_read(v) { |r| let w = read(r); assert(w >= u8(1)); assert(w < u8(10)); let v = w; u8(18) / v } }
fn main() -> unit { let r0 = f(u8(1), u8(200)); assert(r0 == u8(18)); let r1 = f(u8(3), u8(200)); assert(r1 == u8(6)); let r2 = f(u8(8), u8(200)); assert(r2 == u8(2)); let r3 = f(u8(9), u8(200)); assert(r3 == u8(2)); let r4 = f(u8(200), u8(200)); assert(r4 == u8(2)); unit }
