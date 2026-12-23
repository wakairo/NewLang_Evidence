struct P { a: u8, b: u8 }
sum S { A, B(u8), C(P) }
fn f(x: u8, k: usize) -> u8 { let xs = Array<u8, 2>{u8(1), u8(2)}; loop (i = usize(0)) { if (i < k) { let v = loan_read(xs) { |r| read(element(array_span(r), usize(1))) }; let q = u8(9) / v; loan_write(xs) { |r| store(element(array_span(r), usize(1)), u8(0)) }; continue(i + usize(1)); } else { break unit; } }; u8(0) }
fn main() -> unit { let r = f(u8(1), usize(3)); unit }
