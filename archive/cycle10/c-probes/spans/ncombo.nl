fn see(x: u8) -> unit { unit }
fn g(o: Option<span<write,u8>>) -> usize { match o { None => { usize(0) }, Some(s) => { len(s) }, } }
fn h(o: Option<span<write,u8>>, q: Option<span<write,u8>>) -> usize { let a = g(o); let b = g(q); let c = g(o); if (a <= usize(4)) { if (c <= usize(4)) { a + c } else { usize(9) } } else { usize(9) } }
fn z(s: span<read,u8>) -> usize { if (len(s) > usize(0)) { see(read(element(s,usize(0)))) } else { unit }; len(s) }
fn main() -> unit {
 let n = h(Option<span<write,u8>>::None, Option<span<write,u8>>::None); assert(n == usize(0));
 let a = Array<u8,0>{}; let m = loan_write(a) { |r| let s = array_span(r); let x = z(s); let y = h(Option<span<write,u8>>::Some(s), Option<span<write,u8>>::Some(s)); if (x == usize(0)) { y } else { usize(5) } }; assert(m == usize(0));
 let b = Array<u8,2>{u8(1),u8(2)}; let k = loan_write(b) { |r| h(Option<span<write,u8>>::Some(array_span(r)), Option<span<write,u8>>::None) }; assert(k == usize(4)); unit }
