sum S { Dot(u8), Line(u32), }
fn put(a: ref<write,Array<S,3>>, i: usize) -> unit { if (i < usize(3)) { store(element(array_span(a), i), S::Dot(u8(1))); } else { unit } }
fn main() -> unit { let a = Array<S,3>{S::Dot(u8(9)), S::Line(u32(8)), S::Dot(u8(3))}; loan_write(a) { |w| put(w, usize(1)); }; loan_read(a) { |r| match element(array_span(r), usize(1)) { Dot(p) => { let q = read(p); assert(q == u8(1)); }, Line(l) => { assert(false); } } } }
