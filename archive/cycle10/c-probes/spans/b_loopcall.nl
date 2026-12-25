fn wr(q: span<write,usize>) -> unit { if (usize(0)<len(q)) { store(element(q,usize(0)),usize(99)); unit } else { unit } }
fn wo(q: Option<span<write,usize>>) -> unit { match q { None => { unit }, Some(z) => { wr(z) }, } }
fn f(p: span<write,usize>) -> u8 { if (usize(0)<len(p)) { let e = element(p,usize(0)); store(e,usize(1)); loop (k=usize(0)) { if (k<len(p)) { wr(p); continue(k+usize(1)); } else { break unit; } }; let h = read(element(p,usize(0))); let xs = Array<u8,4>{u8(1),u8(2),u8(3),u8(4)}; loan_read(xs) { |x| read(element(array_span(x), h)) } } else { u8(0) } }
fn main() -> unit { unit }
