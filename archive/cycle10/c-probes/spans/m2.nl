fn g(o: Option<span<write,u8>>) -> usize { match o { None => { usize(0) }, Some(s) => { len(s) }, } }
fn h(o: Option<span<write,u8>>) -> usize { let a = g(o); let c = g(o); if (a <= usize(4)) { if (c <= usize(4)) { a + c } else { usize(9) } } else { usize(9) } }
fn z(s: span<read,u8>) -> usize { len(s) }
fn hh(o: Option<span<write,u8>>, q: Option<span<write,u8>>) -> usize { let a = g(o); let b = g(q); a }
fn main() -> unit { let a = Array<u8,0>{}; let m = loan_write(a) { |r| z(array_span(r)) }; let b = Array<u8,2>{u8(1),u8(2)}; let k = loan_write(b) { |r| z(array_span(r)) }; assert(k == usize(2)); unit }
