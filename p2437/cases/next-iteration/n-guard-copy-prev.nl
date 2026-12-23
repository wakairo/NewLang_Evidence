struct P { a: u8, b: u8 }
sum S { A, B(u8), C(P) }
fn f(x: u8, k: usize) -> u8 { let j = usize(0); let ok = usize(0) < usize(1); let xs = Array<u8, 2>{u8(1), u8(2)}; loop (i = usize(0)) { if (i < k) { if (ok) { let v = loan_read(xs) { |r| read(element(array_span(r), j)) }; unit } else { unit }; let g = j < usize(2); loan_write(ok) { |s| store(s, g) }; loan_write(j) { |s| store(s, usize(9)) }; continue(i + usize(1)); } else { break unit; } }; u8(0) }
fn main() -> unit { let r = f(u8(1), usize(3)); unit }
