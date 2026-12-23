struct P { a: usize, b: usize }
fn f(x: usize, k: usize) -> unit { let xs = Array<u8, 2>{u8(1), u8(2)}; let p = P { a: usize(0), b: usize(0) };  loop (i = usize(0)) { if (i < k) { let v = loan_read(xs) { |r| read(element(array_span(r), p@a)) };loan_write(p) { |s| store(s, P { a: usize(9), b: usize(0) }) };continue(i + usize(1)); } else { break unit; } };   unit }
fn main() -> unit { f(usize(0), usize(3)); unit }
