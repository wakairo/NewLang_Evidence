struct T { a: u8, b: usize }
sum S { A, B(u8) }
fn f(n: usize) -> usize { let w = Array<u8, 2>{u8(1), u8(2)}; let out = loop (i = usize(0), t = w) { if (i < n) {  match try_allocate_one<u8>() { None => { unit }, Some(g) => { let OneBacking { allocation, raw } = g; deallocate(allocation, raw); unit }, }; continue(i + usize(1), t); } else { break usize(0); } };  out }
fn main() -> unit { let out = f(usize(3)); let w = out; unit }
