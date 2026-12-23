sum S { A, B(u8) }
struct P { a: u8, b: u8 }
fn put(r: ref<write,usize>, v: usize) -> unit { store(r, v) }
fn bump(r: ref<write,u8>, v: u8) -> unit { store(r, v) }
fn f(x: u8, k: usize) -> u8 { loop (i = usize(0), t = u8(1)) { if (i < k) { let z = u8(9) / t; loan_write(t) { |r| store(r, x) }; continue(i + usize(1), t); } else { break unit; } }; u8(1) }
fn main() -> unit { unit }
