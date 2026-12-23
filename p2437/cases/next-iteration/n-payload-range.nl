struct P { a: u8, b: u8 }
sum S { A, B(u8), C(P) }
fn f(x: u8, k: usize) -> u8 { let s = S::B(u8(1)); loop (i = usize(0)) { if (i < k) { let q = match s { A => { u8(1) }, B(z) => { u8(9) / z }, C(z) => { u8(1) }, }; loan_write(s) { |s| store(s, S::B(u8(0))) }; continue(i + usize(1)); } else { break unit; } }; u8(0) }
fn main() -> unit { let r = f(u8(1), usize(3)); unit }
