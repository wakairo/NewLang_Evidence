sum S { Dot(u8), Line(u32), }
fn main() -> unit { let a = Array<S,3>{S::Dot(u8(9)), S::Line(u32(8)), S::Dot(u8(3))}; loan_write(a) { |w| loop (i = usize(0)) { if (i >= usize(3)) { break unit; } else { unit }; store(element(array_span(w), i), S::Dot(u8(1))); continue(i + usize(1)); } }; }
