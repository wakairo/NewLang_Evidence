struct P { a: u8, b: u8 }
sum S { A, B(u8), C(P) }
fn f(x: u8, k: usize) -> u8 { let lo = usize(0); let hi = usize(1); let xs = Array<u8, 2>{u8(1), u8(2)}; loop (i = usize(0)) { if (i < k) { if (lo < hi) { if (hi < usize(3)) { loan_write(lo) { |s| store(s, usize(7)) }; let v = loan_read(xs) { |r| read(element(array_span(r), lo)) }; unit } else { unit }; unit } else { unit }; continue(i + usize(1)); } else { break unit; } }; u8(0) }
fn main() -> unit { let r = f(u8(1), usize(3)); unit }
