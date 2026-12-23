struct T { a: u8, b: usize }
sum S { A, B(u8) }
fn f(n: usize) -> usize {  let out = loop (i = usize(0), j = n) { if (i < n) {   continue(i + usize(1), i); } else { break j; } };  out }
fn main() -> unit { let out = f(usize(3)); let w = out; unit }
