fn s(a: ref<write, Array<u8, 3>>, i: usize, n: usize) -> unit { if (n > usize(2)) { if (i < usize(3)) { store(element(array_span(a), i), u8(7)); unit } else { unit } } else { unit } }
fn g(i: usize) -> u8 { let p = Array<u8, 3>{u8(1), u8(2), u8(3)}; let q = Array<u8, 3>{u8(4), u8(5), u8(6)}; loan_write(p) { |a| s(a, i, usize(1)) }; loan_read(p) { |r| read(element(array_span(r), usize(1))) } }
fn main() -> unit { let z = g(usize(1)); assert(z == u8(2)); unit }
