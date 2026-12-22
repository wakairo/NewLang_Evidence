fn pick() -> usize { let s = Option<u16>::Some(u16(1)); match s { Some(v) => { return usize(9); }, None => { unit }, }; usize(1) }
fn main() -> unit { let a = Array<u8,3>{u8(1),u8(2),u8(3)}; let i = pick(); let x = loan_read(a) { |r| read(element(array_span(r), i)) }; assert(x == u8(2)); unit }
