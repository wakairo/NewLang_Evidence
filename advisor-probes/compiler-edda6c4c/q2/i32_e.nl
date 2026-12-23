struct T { a: u8, b: usize }
sum S { A, B(u8) }
fn f(n: i32) -> i32 {  let out = loop (i = i32(0)) { if (i < n) {   continue(i + i32(1)); } else { break i; } };  out }
fn main() -> unit { let out = f(i32(3)); let w = out; unit }
