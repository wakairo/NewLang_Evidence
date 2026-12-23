fn s(a: ref<write, Array<u8, 3>>, i: usize) -> u8 { let t = array_span(a); if (i < usize(3)) { let h = read(element(t, i)); if (h > u8(0)) { store(element(t, i), u8(0)); u8(9) / read(element(t, i)) } else { u8(1) } } else { u8(2) } }
fn main() -> unit { let p = Array<u8, 3>{u8(1), u8(2), u8(3)}; let q = Array<u8, 3>{u8(4), u8(5), u8(6)}; let z = loan_write(p) { |a| s(a, usize(1)) }; unit }
