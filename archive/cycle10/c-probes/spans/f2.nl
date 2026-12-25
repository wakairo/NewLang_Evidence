fn g(o: Option<span<write,u8>>) -> usize { match o { None => { usize(0) }, Some(s) => { len(s) }, } }
fn h(o: Option<span<write,u8>>) -> usize { let a = g(o); let c = g(o); if (a <= usize(4)) { if (c <= usize(4)) { a + c } else { usize(9) } } else { usize(9) } }
fn z(s: span<read,u8>) -> usize { len(s) }
fn hh(o: Option<span<write,u8>>, q: Option<span<write,u8>>) -> usize { let a = g(o); let b = g(q); a }
fn main() -> unit { let b = Array<u8,2>{u8(1),u8(2)}; let k = loan_write(b) { |r| hh(Option<span<write,u8>>::Some(array_span(r)), Option<span<write,u8>>::None) }; assert(k == usize(2)); unit }
