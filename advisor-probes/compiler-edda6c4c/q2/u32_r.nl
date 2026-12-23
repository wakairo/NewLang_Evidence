struct T { a: u8, b: usize }
sum S { A, B(u8) }
fn f(n: u32) -> u32 {  let out = loop (i = u32(0), t = u32(0)) { if (i < n) {  match try_allocate_one<u8>() { None => { unit }, Some(g) => { let OneBacking { allocation, raw } = g; deallocate(allocation, raw); unit }, }; continue(i + u32(1), i); } else { break t; } };  out }
fn main() -> unit { let out = f(u32(3)); let w = out; unit }
