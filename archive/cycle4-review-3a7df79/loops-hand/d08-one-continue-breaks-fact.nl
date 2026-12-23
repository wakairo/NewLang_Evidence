sum S { A, B(u8) }
struct P { a: u8, b: u8 }
fn put(r: ref<write,usize>, v: usize) -> unit { store(r, v) }
fn bump(r: ref<write,u8>, v: u8) -> unit { store(r, v) }
fn f(x: u8, k: usize) -> u8 { let t = u8(1); loop (i = usize(0)) { if (i < k) { if (x == u8(200)) { loan_write(t) { |r| store(r, u8(0)) }; continue(i + usize(1)); } else { unit }; let z = u8(9) / t; continue(i + usize(1)); } else { break unit; } }; u8(1) }
fn main() -> unit { unit }
