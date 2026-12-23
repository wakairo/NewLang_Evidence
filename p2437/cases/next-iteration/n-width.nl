struct P { a: usize, b: usize }
fn f(x: usize, k: usize) -> unit { let xs = Array<u8, 2>{u8(1), u8(2)}; let n = u16(1);  loop (i = usize(0)) { if (i < k) { let y = usize(n); if (n < u16(2)) { unit } else { unit };let v = loan_read(xs) { |r| read(element(array_span(r), y)) };loan_write(n) { |s| store(s, u16(300)) };continue(i + usize(1)); } else { break unit; } };   unit }
fn main() -> unit { f(usize(0), usize(3)); unit }
