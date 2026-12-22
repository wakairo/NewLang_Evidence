fn pick(k: bool) -> usize { let s = if (k) { Option<u16>::Some(u16(1)) } else { Option<u16>::None }; match s { Some(v) => { return usize(2); }, None => { unit }, }; usize(1) }
fn main() -> unit { let a = Array<u8,3>{u8(1),u8(2),u8(3)}; let i = pick(true); let x = loan_read(a) { |r| read(element(array_span(r), i)) }; assert(x == u8(3)); unit }
