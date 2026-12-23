fn h(a: ref<write, Array<u8, 3>>, x: u8, n: usize) -> unit { let s = array_span(a); loop (i = usize(0)) { if (i < n && i < usize(3)) { store(element(s, i), x); continue(i + usize(1)); } else { break unit; } }; unit }
fn main() -> unit { let p = Array<u8, 3>{u8(1), u8(2), u8(3)}; let q = Array<u8, 3>{u8(4), u8(5), u8(6)}; loan_write(p) { |a| h(a, u8(9), usize(3)) }; unit }
