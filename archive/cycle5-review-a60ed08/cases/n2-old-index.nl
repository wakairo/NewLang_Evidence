fn s(a: ref<write, Array<u8, 3>>, i: usize, x: u8) -> unit { let t = array_span(a); if (i < usize(3)) { store(element(t, i), x); unit } else { unit } }
fn g(i: usize, x: u8) -> u8 { let p = Array<u8, 3>{u8(1), u8(2), u8(3)}; let q = Array<u8, 3>{u8(4), u8(5), u8(6)}; let k = loan_read(p) { |r| read(element(array_span(r), usize(0))) }; loan_write(p) { |a| s(a, i, x) }; let e = loan_read(p) { |r| read(element(array_span(r), usize(0))) }; loan_read(q) { |r| read(element(array_span(r), usize(e))) } }
fn main() -> unit { let z = g(usize(0), u8(9)); unit }
