sum S { A, B(u8) }
struct P { a: u8, b: u8 }
fn put(r: ref<write,usize>, v: usize) -> unit { store(r, v) }
fn bump(r: ref<write,u8>, v: u8) -> unit { store(r, v) }
fn f(x: u8, k: usize) -> u8 { let a = u8(1); let b = u8(1); let c = u8(1); loop (i = usize(0)) { if (i < k) { let z = u8(9) / a; let t = b; let w = c; loan_write(a) { |r| store(r, t) };loan_write(b) { |r| store(r, w) };loan_write(c) { |r| store(r, x) }; continue(i + usize(1)); } else { break unit; } }; u8(1) }
fn main() -> unit { unit }
