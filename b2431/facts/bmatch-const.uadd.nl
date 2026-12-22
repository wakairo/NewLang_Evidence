struct P { a: usize, b: usize }
struct Q { p: P, c: usize }
sum S { A, B(usize) }
fn same(x: usize) -> usize { x }
fn konst() -> usize { usize(9) }
fn clamp(x: usize) -> usize { if (x < usize(9)) { x } else { usize(9) } }
fn small(x: usize) -> bool { x < usize(9) }
fn f(x: usize, y: usize) -> usize { let s = if (x < usize(9)) { S::B(x) } else { S::A }; let v = loan_read(s) { |p| match p { A => { usize(9) }, B(q) => { usize(9) } } }; v + usize(18446744073709551606) }
fn main() -> unit { let r0 = f(usize(0), usize(200)); assert(r0 == usize(18446744073709551615)); let r1 = f(usize(3), usize(200)); assert(r1 == usize(18446744073709551615)); let r2 = f(usize(8), usize(200)); assert(r2 == usize(18446744073709551615)); let r3 = f(usize(9), usize(200)); assert(r3 == usize(18446744073709551615)); let r4 = f(usize(200), usize(200)); assert(r4 == usize(18446744073709551615)); unit }
