struct P { a: usize, b: usize }
struct Q { p: P, c: usize }
sum S { A, B(usize) }
fn same(x: usize) -> usize { x }
fn konst() -> usize { usize(9) }
fn clamp(x: usize) -> usize { if (x < usize(9)) { x } else { usize(9) } }
fn small(x: usize) -> bool { x < usize(9) }
fn f(x: usize, y: usize) -> usize { if (x < usize(9)) { loop (n = u8(0)) { if (n < u8(2)) { continue(n + u8(1)); } else { let v = x; break v + usize(18446744073709551606); } } } else { usize(18446744073709551615) } }
fn main() -> unit { let r0 = f(usize(0), usize(200)); assert(r0 == usize(18446744073709551606)); let r1 = f(usize(3), usize(200)); assert(r1 == usize(18446744073709551609)); let r2 = f(usize(8), usize(200)); assert(r2 == usize(18446744073709551614)); let r3 = f(usize(9), usize(200)); assert(r3 == usize(18446744073709551615)); let r4 = f(usize(200), usize(200)); assert(r4 == usize(18446744073709551615)); unit }
