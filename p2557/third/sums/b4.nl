sum S { Dot(u8), Line(u32), }
fn val(s: S) -> u32 { match s { Dot(d) => { u32(d) }, Line(l) => { l } } }
fn at(a: Array<S,3>, i: usize) -> u32 { if (i >= usize(3)) { return u32(1000); } else { unit }; loan_read(a) { |r| let s = read(element(array_span(r), i)); val(s) } }
fn f(k: usize) -> u32 { let a = Array<S,3>{S::Dot(u8(9)), S::Line(u32(8)), S::Line(u32(7))}; if (k >= usize(3)) { return u32(0); } else { unit }; loan_write(a) { |w| loop (i = usize(0)) { if (i >= k) { break unit; } else { unit }; store(element(array_span(w), i), S::Line(u32(0))); continue(i + usize(1)); } }; let x = loan_read(a) { |r| read(element(array_span(r), usize(1))) }; match x { Dot(d) => { u32(0) }, Line(l) => { u32(1) / l } } }
