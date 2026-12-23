struct P { a: u8, b: u8 }
sum S { A, B(u8), C(P) }
fn f(k: usize) -> unit { let s = S::B(u8(1)); loop (i = usize(0)) { if (i < k) { loan_write(s) { |m| match m { A => { unit }, B(z) => { store(m, S::B(u8(2))); store(z, u8(3)); }, C(z) => { unit }, } }; continue(i + usize(1)); } else { break unit; } }; unit }
fn main() -> unit { f(usize(2)); unit }
