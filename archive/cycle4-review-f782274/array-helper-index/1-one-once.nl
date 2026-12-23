fn s(a: ref<write, Array<u8, 3>>, i: usize, x: u8) -> unit { let t = array_span(a); if (i < usize(3)) { store(element(t, i), x); unit } else { unit } }
fn main() -> unit { let p = Array<u8, 3>{u8(1), u8(2), u8(3)}; let q = Array<u8, 3>{u8(4), u8(5), u8(6)}; loan_write(p) { |a| s(a, usize(1), u8(7)) }; unit }
