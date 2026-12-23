struct T { a: u8, b: usize }
sum S { A, B(u8) }
fn f(n: usize) -> u8 { let z = loop (i = usize(0)) { if (i < n) { continue(i + usize(1)); } else { break u8(3); } }; let out = loop (i = usize(0), t = z) { if (i < n) {  match try_allocate_one<u8>() { None => { unit }, Some(g) => { let OneBacking { allocation, raw } = g; deallocate(allocation, raw); unit }, }; continue(i + usize(1), t); } else { break t; } };  out }
fn main() -> unit { let out = f(usize(3)); let w = out; unit }
