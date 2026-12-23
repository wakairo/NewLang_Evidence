sum S { A, B(u8) }
struct P { a: u8, b: u8 }
fn put(r: ref<write,usize>, v: usize) -> unit { store(r, v) }
fn bump(r: ref<write,u8>, v: u8) -> unit { store(r, v) }
fn f(x: u8, k: usize) -> u8 { let t = u8(0); loop (i = usize(0)) { if (i < k) { loan_write(t) { |r| store(r, u8(0)) }; continue(i + usize(1)); } else { loan_write(t) { |r| store(r, u8(3)) }; break unit; } }; u8(9) / t }
fn main() -> unit { let r = f(u8(3), usize(2)); unit }
