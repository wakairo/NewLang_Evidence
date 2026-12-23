struct P { a: usize, b: usize }
fn f(x: usize, k: usize) -> unit { let xs = Array<u8, 2>{u8(1), u8(2)}; let j = x; if (j < usize(2)) { loop (i = usize(0)) { if (i < k) { let v = loan_read(xs) { |r| read(element(array_span(r), j)) };loan_write(j) { |s| store(s, usize(1)) };continue(i + usize(1)); } else { break unit; } }; let v = loan_read(xs) { |r| read(element(array_span(r), j)) }; unit } else { unit }; unit }
fn main() -> unit { f(usize(0), usize(3)); unit }
