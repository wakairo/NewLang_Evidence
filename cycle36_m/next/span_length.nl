fn f(x: span<read,u8>, k: usize) -> Option<usize> { if (k < len(x)) { Option<usize>::Some(k) } else { Option<usize>::None } }
export(c) fn go(b: usize) -> u8 { let v = Array<u8,4>{u8(1),u8(2),u8(3),u8(4)}; loan_read(v) { |r| let s = array_span(r); match f(s, b) { None => { u8(0) }, Some(i) => { read(element(s, i)) }, } } }
fn main() -> unit { unit }
