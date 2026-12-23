sum S { A, B(u8) }
struct P { a: u8, b: u8 }
fn put(r: ref<write,usize>, v: usize) -> unit { store(r, v) }
fn bump(r: ref<write,u8>, v: u8) -> unit { store(r, v) }
fn f(x: u8, k: usize) -> u8 { let t = u8(0); loop (i = usize(0)) { if (i < k) { let c = t; if (c > u8(0)) { let z = u8(9) / c; unit } else { unit };loan_write(t) { |r| store(r, x) }; continue(i + usize(1)); } else { break unit; } }; u8(1) }
fn main() -> unit { let r = f(u8(3), usize(2)); unit }
