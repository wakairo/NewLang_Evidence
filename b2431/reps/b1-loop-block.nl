struct P { a: u8, b: u8 }
fn main() -> unit { let p = P { a: u8(1), b: u8(2) }; let r = loop (n = usize(0)) { if ({ let c = n < usize(2); c }) { let old = loan_write(p@a) { |w| replace(w, u8(5)) }; continue(n + usize(1)); } else { break n; } }; unit }
