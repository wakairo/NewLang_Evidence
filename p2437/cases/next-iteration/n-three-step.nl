struct P { a: usize, b: usize }
fn f(x: usize, k: usize) -> unit { let xs = Array<u8, 2>{u8(1), u8(2)}; let a = usize(0); let b = usize(0); let c = usize(0); let d = usize(7);  loop (i = usize(0)) { if (i < k) { let v = loan_read(xs) { |r| read(element(array_span(r), a)) };let t = b;loan_write(a) { |s| store(s, t) };let u = c;loan_write(b) { |s| store(s, u) };let z = d;loan_write(c) { |s| store(s, z) };continue(i + usize(1)); } else { break unit; } };   unit }
fn main() -> unit { f(usize(0), usize(3)); unit }
