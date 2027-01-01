sum Side { L, R, }
struct P2 { a: HeapArray<u8>, b: HeapArray<u8> }
export(c) fn go(p: bool, q: bool, n: usize) -> u8 { match try_heap_array<u8>(usize(1)) { None => { u8(0) }, Some(h1) => { match try_heap_array<u8>(usize(8)) { None => { release_heap(h1); u8(0) }, Some(h0) => { let s2 = P2 { a: h0, b: h1 }; let seen = loan_write(s2) { |w| loop (i = usize(0), acc = u8(0)) { if (i >= n) { break acc; } else { unit }; let v = { let s = array_span(w@a); read(element(s, usize(3))) }; let x = match try_heap_array<u8>(usize(2)) { None => { false }, Some(t) => { release_heap(replace(w@a, t)); true } }; continue(i + usize(1), v); } }; let P2 { a, b } = s2; release_heap(a); release_heap(b); seen } } } } }
fn main() -> unit { unit }
