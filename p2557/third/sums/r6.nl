sum S { Dot(u8), Line(u32), }
fn val(s: S) -> u32 { match s { Dot(d) => { u32(d) }, Line(l) => { l } } }
fn at(a: Array<S,3>, i: usize) -> u32 { if (i >= usize(3)) { return u32(1000); } else { unit }; loan_read(a) { |r| let s = read(element(array_span(r), i)); val(s) } }
fn put(w: ref<write,Array<S,3>>, i: usize, s: S) -> u32 { if (i >= usize(3)) { return u32(0); } else { unit }; let old = replace(element(array_span(w), i), s); val(old) }
fn main() -> unit { let a = Array<S,3>{S::Dot(u8(9)), S::Line(u32(8)), S::Line(u32(7))}; let p = loan_write(a) { |w| put(w, usize(2), S::Dot(u8(77))) }; let x = at(a, usize(0)); let y = at(a, usize(1)); let z = at(a, usize(2)); assert(p == u32(7)); assert(z == u32(77)); assert(y == u32(8)); }
