sum M { N, V(u8) }
fn s(a: ref<write, Array<M, 3>>, i: usize) -> unit { if (i < usize(3)) { store(element(array_span(a), i), M::V(u8(5))); unit } else { unit } }
fn main() -> unit { let p = Array<M, 3>{M::N, M::N, M::N}; loan_write(p) { |a| s(a, usize(1)) }; let m = loan_read(p) { |r| read(element(array_span(r), usize(1))) }; let v = match m { N => { u8(0) }, V(k) => { k }, }; assert(v == u8(5)); unit }
