struct P { a: u8, b: u8 }
struct Q { p: P, c: u8 }
sum S { A, B(u8) }
fn same(x: u8) -> u8 { x }
fn konst() -> u8 { u8(9) }
fn clamp(x: u8) -> u8 { if (x >= u8(1) && x < u8(9)) { x } else { u8(9) } }
fn small(x: u8) -> bool { x >= u8(1) && x < u8(9) }
fn f(x: u8, y: u8) -> u8 { if (x >= u8(1) && x < u8(9)) { loop (v = x, n = u8(0)) { if (n < u8(2)) { continue(y, n + u8(1)); } else { break u8(18) / v; } } } else { u8(2) } }
fn main() -> unit { unit }
