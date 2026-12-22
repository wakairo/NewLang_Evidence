struct P { a: usize, b: usize }
struct Q { p: P, c: usize }
sum S { A, B(usize) }
fn same(x: usize) -> usize { x }
fn konst() -> usize { usize(9) }
fn clamp(x: usize) -> usize { if (x < usize(9)) { x } else { usize(9) } }
fn small(x: usize) -> bool { x < usize(9) }
fn f(x: usize, y: usize) -> usize { let v = if (x < usize(9)) { x } else { usize(9) }; assert(v < usize(10)); loan_write(v) { |r| store(r, x) }; v + usize(18446744073709551606) }
fn main() -> unit { unit }
