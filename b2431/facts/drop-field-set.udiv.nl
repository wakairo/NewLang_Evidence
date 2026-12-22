struct P { a: usize, b: usize }
struct Q { p: P, c: usize }
sum S { A, B(usize) }
fn same(x: usize) -> usize { x }
fn konst() -> usize { usize(9) }
fn clamp(x: usize) -> usize { if (x >= usize(1) && x < usize(9)) { x } else { usize(9) } }
fn small(x: usize) -> bool { x >= usize(1) && x < usize(9) }
fn f(x: usize, y: usize) -> usize { let p = P { a: x, b: usize(9) }; assert(p@a >= usize(1)); assert(p@a < usize(10)); loan_write(p) { |r| store(r, P { a: y, b: usize(9) }) }; let v = p@a; usize(18) / v }
fn main() -> unit { unit }
