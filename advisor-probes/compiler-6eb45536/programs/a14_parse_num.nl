struct P { v: u32, pos: usize }
sum R { Ok(P), Bad, }
fn num(a: ref<read,Array<u8,5>>) -> R { let s = array_span(a); loop (p = P { v: u32(0), pos: usize(0) }) { let i = p@pos; let v = p@v; if (i < usize(5)) { let c = read(element(s,i)); if (c < u8(10)) { if (v < u32(1000000)) { let t = v * u32(10); let n = t + u32(c); continue(P { v: n, pos: i + usize(1) }); } else { break R::Bad; } } else { break R::Ok(p); } } else { break R::Ok(p); } } }
fn main() -> unit { let a = Array<u8,5>{u8(5),u8(3),u8(4),u8(1),u8(2)}; let z = loan_read(a) { |r| num(r) }; let w = match z { Ok(p) => { p@v }, Bad => { u32(0) }, }; assert(w == u32(53412)); unit }
