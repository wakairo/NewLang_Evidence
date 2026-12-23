fn s(a: ref<write, Array<u8, 3>>, b: ref<write, Array<u8, 3>>, i: usize) -> u8 { if (i < usize(3)) { store(element(array_span(a), usize(1)), u8(1)); store(element(array_span(b), i), u8(0)); u8(9) / read(element(array_span(a), usize(1))) } else { u8(1) } }
fn g(i: usize) -> u8 { let p = Array<u8, 3>{u8(1), u8(2), u8(3)}; let q = Array<u8, 3>{u8(4), u8(5), u8(6)}; loan_write(p) { |a| loan_write(q) { |b| s(a, b, i) } } }
fn main() -> unit { let z = g(usize(1)); assert(z == u8(9)); unit }
