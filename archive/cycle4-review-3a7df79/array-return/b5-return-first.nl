fn h(a: ref<write, Array<u8, 3>>, x: u8, n: usize) -> u8 { let s = array_span(a); if (x == u8(5)) { store(element(s, usize(0)), x); return x; } else { unit }; store(element(s, usize(1)), x); u8(0) }
fn main() -> unit { let p = Array<u8, 3>{u8(1), u8(2), u8(3)}; let q = Array<u8, 3>{u8(4), u8(5), u8(6)}; loan_write(p) { |a| { let z = h(a, u8(9), usize(3)); unit } }; unit }
