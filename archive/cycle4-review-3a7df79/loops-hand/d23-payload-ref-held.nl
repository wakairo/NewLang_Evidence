sum S { A, B(u8) }
struct P { a: u8, b: u8 }
fn put(r: ref<write,usize>, v: usize) -> unit { store(r, v) }
fn bump(r: ref<write,u8>, v: u8) -> unit { store(r, v) }
fn f(x: u8, k: usize) -> u8 { let s = S::B(u8(1)); loop (i = usize(0)) { if (i < k) { match s { A => { unit }, B(v) => { loan_write(s) { |r| store(r, S::A) }; unit }, }; continue(i + usize(1)); } else { break unit; } }; match s { A => { u8(0) }, B(v) => { v }, } }
fn main() -> unit { unit }
