fn s(a: ref<write, Array<u8, 3>>, i: usize, n: usize) -> unit { if (i < n) { if (n <= usize(3)) { store(element(array_span(a), i), u8(7)); unit } else { unit } } else { unit } }
fn g(i: usize) -> unit { let p = Array<u8, 3>{u8(1), u8(2), u8(3)}; let q = Array<u8, 3>{u8(4), u8(5), u8(6)}; loan_write(p) { |a| s(a, i, usize(3)) }; loan_write(q) { |a| s(a, i, usize(0)) }; unit }
fn main() -> unit { g(usize(1)); unit }
