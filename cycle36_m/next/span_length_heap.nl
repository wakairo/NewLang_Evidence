fn f(x: span<read,u8>, k: usize) -> Option<usize> { if (k < len(x)) { Option<usize>::Some(k) } else { Option<usize>::None } }
export(c) fn go(a: usize, b: usize) -> u8 { match try_heap_array<u8>(b) { None => { u8(0) }, Some(x) => { let z = loan_read(x) { |r| let s = array_span(r); match f(s, a) { None => { u8(0) }, Some(i) => { read(element(s, i)) }, } }; release_heap(x); z }, } }
fn main() -> unit { unit }
