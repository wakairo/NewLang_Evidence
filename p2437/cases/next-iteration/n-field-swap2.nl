struct P { a: usize, b: usize }
fn f(x: usize, k: usize) -> unit { let xs = Array<u8, 2>{u8(1), u8(2)}; let p = P { a: usize(0), b: usize(1) }; let q = usize(5);  loop (i = usize(0)) { if (i < k) { let v = loan_read(xs) { |r| read(element(array_span(r), p@a)) };let t = p@b; loan_write(p@a) { |s| store(s, t) };loan_write(p@b) { |s| store(s, q) };continue(i + usize(1)); } else { break unit; } };   unit }
fn main() -> unit { f(usize(0), usize(3)); unit }
