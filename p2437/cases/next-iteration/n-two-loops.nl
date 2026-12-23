struct P { a: usize, b: usize }
fn f(x: usize, k: usize) -> unit { let xs = Array<u8, 2>{u8(1), u8(2)}; let j = usize(0);  loop (i = usize(0)) { if (i < k) { loan_write(j) { |s| store(s, usize(9)) };continue(i + usize(1)); } else { break unit; } }; loop (i = usize(0)) { if (i < k) { let v = loan_read(xs) { |r| read(element(array_span(r), j)) };continue(i + usize(1)); } else { break unit; } };  unit }
fn main() -> unit { f(usize(0), usize(3)); unit }
