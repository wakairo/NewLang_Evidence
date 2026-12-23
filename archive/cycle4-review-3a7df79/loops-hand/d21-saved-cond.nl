sum S { A, B(u8) }
struct P { a: u8, b: u8 }
fn put(r: ref<write,usize>, v: usize) -> unit { store(r, v) }
fn bump(r: ref<write,u8>, v: u8) -> unit { store(r, v) }
fn f(x: u8, k: usize) -> u8 { let m = Array<u8, 3>{u8(1), u8(2), u8(3)};let j = usize(0); loop (i = usize(0)) { if (i < k) { let ok = j < usize(3); loan_write(j) { |r| store(r, k) };if (ok) { let z = loan_read(m) { |r| read(element(array_span(r), j)) }; unit } else { unit }; continue(i + usize(1)); } else { break unit; } }; u8(1) }
fn main() -> unit { unit }
