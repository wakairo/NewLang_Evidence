struct P { a: u16, b: u16 }
struct Q { p: P, c: u16 }
sum S { A, B(u16) }
fn same(x: u16) -> u16 { x }
fn konst() -> u16 { u16(9) }
fn clamp(x: u16) -> u16 { if (x < u16(9)) { x } else { u16(9) } }
fn small(x: u16) -> bool { x < u16(9) }
fn f(x: u16, y: u16) -> u8 { let z = x; let v = if (x < u16(9)) { x } else { u16(9) }; loan_read(v) { |r| let w = read(r); assert(w < u16(10)); let v = w; u8(v) } }
fn main() -> unit { let r0 = f(u16(0), u16(200)); assert(r0 == u8(0)); let r1 = f(u16(3), u16(200)); assert(r1 == u8(3)); let r2 = f(u16(8), u16(200)); assert(r2 == u8(8)); let r3 = f(u16(9), u16(200)); assert(r3 == u8(9)); let r4 = f(u16(200), u16(200)); assert(r4 == u8(9)); unit }
