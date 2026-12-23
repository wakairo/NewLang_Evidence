struct P { a: u8, b: u8 }
sum S { A, B(u8), C(P) }
fn f(x: u8, k: usize) -> u8 {  loop (i = usize(0), p = P { a: u8(1), b: u8(0) }) { if (i < k) { let q = u8(9) / p@a; continue(i + usize(1), P { a: p@b, b: u8(1) }); } else { break unit; } }; u8(0) }
fn main() -> unit { let r = f(u8(1), usize(3)); unit }
