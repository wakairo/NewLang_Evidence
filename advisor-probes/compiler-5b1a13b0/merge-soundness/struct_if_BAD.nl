sum Side { L, R, }
struct P2 { a: HeapArray<u8>, b: HeapArray<u8> }
export(c) fn go(p: bool, q: bool, n: usize) -> u8 { match try_heap_array<u8>(usize(1)) { None => { u8(0) }, Some(h1) => { match try_heap_array<u8>(usize(8)) { None => { release_heap(h1); u8(0) }, Some(h0) => { let s2 = P2 { a: h0, b: h1 }; loan_write(s2) { |w| if (p) { let x = match try_heap_array<u8>(usize(2)) { None => { false }, Some(t) => { release_heap(replace(w@a, t)); true } }; } else { unit }; }; let seen = loan_read(s2) { |r| let s = array_span(r@a); read(element(s, usize(3))) }; let P2 { a, b } = s2; release_heap(a); release_heap(b); seen } } } } }
fn main() -> unit { unit }
