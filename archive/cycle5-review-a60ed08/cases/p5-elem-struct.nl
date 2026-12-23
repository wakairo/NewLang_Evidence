struct P { a: u8, b: usize }
fn s(a: ref<write, Array<P, 2>>, i: usize) -> unit { if (i < usize(2)) { store(element(array_span(a), i), P { a: u8(5), b: usize(6) }); unit } else { unit } }
fn main() -> unit { let p = Array<P, 2>{P { a: u8(1), b: usize(2) }, P { a: u8(3), b: usize(4) }}; loan_write(p) { |a| s(a, usize(1)) }; let m = loan_read(p) { |r| read(element(array_span(r), usize(1))) }; let v = m@b; assert(v == usize(6)); let m0 = loan_read(p) { |r| read(element(array_span(r), usize(0))) }; let v0 = m0@b; assert(v0 == usize(2)); unit }
