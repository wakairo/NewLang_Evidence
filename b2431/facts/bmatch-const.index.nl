struct P { a: usize, b: usize }
struct Q { p: P, c: usize }
sum S { A, B(usize) }
fn same(x: usize) -> usize { x }
fn konst() -> usize { usize(9) }
fn clamp(x: usize) -> usize { if (x < usize(9)) { x } else { usize(9) } }
fn small(x: usize) -> bool { x < usize(9) }
fn f(x: usize, y: usize) -> u8 { let t = Array<u8,10>{u8(0),u8(1),u8(2),u8(3),u8(4),u8(5),u8(6),u8(7),u8(8),u8(9)}; let s = if (x < usize(9)) { S::B(x) } else { S::A }; let v = loan_read(s) { |p| match p { A => { usize(9) }, B(q) => { usize(9) } } }; loan_read(t) { |r| read(element(array_span(r), v)) } }
fn main() -> unit { let r0 = f(usize(0), usize(200)); assert(r0 == u8(9)); let r1 = f(usize(3), usize(200)); assert(r1 == u8(9)); let r2 = f(usize(8), usize(200)); assert(r2 == u8(9)); let r3 = f(usize(9), usize(200)); assert(r3 == u8(9)); let r4 = f(usize(200), usize(200)); assert(r4 == u8(9)); unit }
