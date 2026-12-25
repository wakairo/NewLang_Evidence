struct Cur { pos: usize, end: usize }
fn f(s: span<read,u8>, c: ref<write,Cur>) -> Option<u8> { if (read(c@pos) <= len(s)) { let p = read(c@pos); let v = read(element(s, p)); store(c@pos, p + usize(1)); Option<u8>::Some(v) } else { Option<u8>::None } }
fn main() -> unit { let a = Array<u8,5>{u8(3), u8(1), u8(4), u8(1), u8(5)}; let g = Cur { pos: usize(2), end: usize(5) }; let k = loan_read(a) { |r| loan_write(g) { |z| match f(array_span(r), z) { None => { u8(0) }, Some(v) => { v }, } } }; assert(k == u8(4));  unit }
