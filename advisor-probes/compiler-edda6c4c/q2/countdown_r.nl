struct T { a: u8, b: usize }
sum S { A, B(u8) }
fn f(n: usize) -> usize {  let out = loop (left = n) { if (usize(0) < left) {  match try_allocate_one<u8>() { None => { unit }, Some(g) => { let OneBacking { allocation, raw } = g; deallocate(allocation, raw); unit }, }; continue(left - usize(1)); } else { break usize(0); } };  out }
fn main() -> unit { let out = f(usize(3)); let w = out; unit }
