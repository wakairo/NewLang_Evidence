sum Side { L, R, }
struct P2 { a: HeapArray<u8>, b: HeapArray<u8> }
export(c) fn go(p: bool, q: bool, n: usize) -> u8 { match try_heap_array<u8>(usize(1)) { None => { u8(0) }, Some(h1) => { match try_heap_array<u8>(usize(8)) { None => { release_heap(h1); u8(0) }, Some(h0) => { let t = if (p) { Side::L } else { Side::R }; match t { L => { let o = loan_write(h0) { |w| replace(w, h1) }; release_heap(o) }, R => { release_heap(h1) }, }; let seen = loan_read(h0) { |h| let s = array_span(h); read(element(s, usize(3))) }; release_heap(h0); seen } } } } }
fn main() -> unit { unit }
