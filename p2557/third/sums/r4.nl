sum S { Dot(u8), Line(u32), }
fn val(s: S) -> u32 { match s { Dot(d) => { u32(d) }, Line(l) => { l } } }
fn at(a: Array<S,3>, i: usize) -> u32 { if (i >= usize(3)) { return u32(1000); } else { unit }; loan_read(a) { |r| let s = read(element(array_span(r), i)); val(s) } }
fn main() -> unit { let a = loop (x = Array<S,3>{S::Dot(u8(1)), S::Dot(u8(2)), S::Dot(u8(3))}, i = usize(0)) { if (i >= usize(3)) { break x; } else { unit }; loan_write(x) { |w| store(element(array_span(w), i), S::Line(u32(40))); }; continue(x, i + usize(1)); }; let x = at(a, usize(0)); let y = at(a, usize(1)); let z = at(a, usize(2)); assert(x == u32(40)); assert(z == u32(40)); }
