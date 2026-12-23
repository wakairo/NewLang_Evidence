sum S { A, B(u8) }
struct P { a: u8, b: u8 }
fn put(r: ref<write,usize>, v: usize) -> unit { store(r, v) }
fn bump(r: ref<write,u8>, v: u8) -> unit { store(r, v) }
fn f(x: u8, k: usize) -> u8 { let c = usize(5); loop (i = usize(0)) { let v = c; if (v > usize(0)) { let y = v - usize(1); loan_write(c) { |r| store(r, y) }; continue(i); } else { break unit; } }; u8(1) }
fn main() -> unit { let r = f(u8(3), usize(2)); unit }
