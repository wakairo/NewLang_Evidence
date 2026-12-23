sum S { A, B(u8) }
struct P { a: u8, b: u8 }
fn put(r: ref<write,usize>, v: usize) -> unit { store(r, v) }
fn bump(r: ref<write,u8>, v: u8) -> unit { store(r, v) }
fn f(x: u8, k: usize) -> u8 { let m = Array<u8, 3>{u8(1), u8(2), u8(3)};let j = usize(0); loop (i = usize(0)) { if (i < k) { let c = j; if (c < usize(3)) { let z = loan_read(m) { |r| read(element(array_span(r), c)) }; unit } else { unit };loan_write(j) { |r| store(r, k) }; continue(i + usize(1)); } else { break unit; } }; u8(1) }
fn main() -> unit { let r = f(u8(3), usize(2)); unit }
