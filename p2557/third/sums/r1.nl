sum S { Dot(u8), Line(u32), }
fn val(s: S) -> u32 { match s { Dot(d) => { u32(d) }, Line(l) => { l } } }
fn at(a: Array<S,3>, i: usize) -> u32 { if (i >= usize(3)) { return u32(1000); } else { unit }; loan_read(a) { |r| let s = read(element(array_span(r), i)); val(s) } }
fn f(c: bool) -> Array<S,3> { let a = Array<S,3>{S::Dot(u8(9)), S::Line(u32(8)), S::Line(u32(7))}; loan_write(a) { |w| if (c) { store(element(array_span(w), usize(0)), S::Line(u32(1))); } else { unit } }; a }
fn main() -> unit { { let a = f(true); let x = at(a, usize(0)); let y = at(a, usize(1)); let z = at(a, usize(2)); assert(x == u32(1)); assert(y == u32(8)); assert(z == u32(7)); }; let a = f(false); let x = at(a, usize(0)); let y = at(a, usize(1)); let z = at(a, usize(2)); assert(x == u32(9)); assert(y == u32(8)); }
