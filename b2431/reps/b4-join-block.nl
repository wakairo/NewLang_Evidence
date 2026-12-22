struct P { a: u8, b: u8 }
fn main() -> unit { let p = P { a: u8(1), b: u8(2) }; let r = loop (n = usize(6)) { if ({ let c = n < usize(7); c }) { continue(usize(7)); } else { let old = loan_write(p@a) { |w| replace(w, u8(5)) }; break old; } }; unit }
