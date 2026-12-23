struct P { a: u8, b: u8 }
sum S { A, B(u8), C(P) }
fn z(p: ref<write, u8>) -> unit { store(p, u8(0)); unit }
fn f(k: usize) -> u8 { let d = u8(1); loop (i = usize(0)) { if (i < k) { let q = u8(9) / d; loan_write(d) { |s| z(s) }; continue(i + usize(1)); } else { break unit; } }; d }
fn main() -> unit { let r = f(usize(3)); unit }
