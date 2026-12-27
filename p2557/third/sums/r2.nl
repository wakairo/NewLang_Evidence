sum S { Dot(u8), Line(u32), }
fn val(s: S) -> u32 { match s { Dot(d) => { u32(d) }, Line(l) => { l } } }
fn at(a: Array<S,3>, i: usize) -> u32 { if (i >= usize(3)) { return u32(1000); } else { unit }; loan_read(a) { |r| let s = read(element(array_span(r), i)); val(s) } }
fn f(n: usize) -> Array<S,3> { let a = Array<S,3>{S::Dot(u8(9)), S::Line(u32(8)), S::Line(u32(7))}; loan_write(a) { |w| loop (i = usize(0)) { if (i >= n) { break unit; } else { unit }; if (i < usize(3)) { store(element(array_span(w), i), S::Dot(u8(5))); } else { unit }; continue(i + usize(1)); } }; a }
fn main() -> unit { let a = f(usize(2)); let x = at(a, usize(0)); let y = at(a, usize(1)); let z = at(a, usize(2)); assert(x == u32(5)); assert(y == u32(5)); assert(z == u32(7)); }
