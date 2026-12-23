struct P { a: usize, b: usize }
fn f(x: usize, k: usize) -> unit { let xs = Array<u8, 2>{u8(1), u8(2)};   loop (i = usize(0), j = usize(0)) { if (i < k) { if (j < usize(2)) { unit } else { return unit; };let v = loan_read(xs) { |r| read(element(array_span(r), j)) };continue(i + usize(1), j + usize(1)); } else { break unit; } };   unit }
fn main() -> unit { f(usize(0), usize(3)); unit }
