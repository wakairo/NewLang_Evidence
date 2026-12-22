struct P { a: usize, b: usize }
struct Q { p: P, c: usize }
sum S { A, B(usize) }
fn same(x: usize) -> usize { x }
fn konst() -> usize { usize(9) }
fn clamp(x: usize) -> usize { if (x < usize(9)) { x } else { usize(9) } }
fn small(x: usize) -> bool { x < usize(9) }
fn f(x: usize, y: usize) -> u8 { let t = Array<u8,10>{u8(0),u8(1),u8(2),u8(3),u8(4),u8(5),u8(6),u8(7),u8(8),u8(9)}; let p = P { a: x, b: usize(9) }; assert(p@a < usize(10)); loan_write(p) { |r| store(r, P { a: y, b: usize(9) }) }; let v = p@a; loan_read(t) { |r| read(element(array_span(r), v)) } }
fn main() -> unit { unit }
