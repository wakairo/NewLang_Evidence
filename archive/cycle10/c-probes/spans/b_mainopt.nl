fn wr(q: span<write,usize>) -> unit { if (usize(0)<len(q)) { store(element(q,usize(0)),usize(99)); unit } else { unit } }
fn wo(q: Option<span<write,usize>>) -> unit { match q { None => { unit }, Some(z) => { wr(z) }, } }
fn main() -> unit { let a = Array<usize,2>{usize(1),usize(2)}; loan_write(a) { |r| let s = array_span(r); store(element(s,usize(0)),usize(1)); wo(Option<span<write,usize>>::Some(s)); let h = read(element(s,usize(0))); let v = { let xs = Array<u8,4>{u8(1),u8(2),u8(3),u8(4)}; loan_read(xs) { |x| read(element(array_span(x), h)) } }; assert(v == u8(2)); unit }; unit }
