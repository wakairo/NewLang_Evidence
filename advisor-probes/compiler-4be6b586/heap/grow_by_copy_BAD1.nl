struct Vec { buf: HeapArray<u8>, n: usize }
fn copy(d: span<write,u8>, s: span<read,u8>) -> unit { loop (i = usize(0)) { if (i < len(s)) { if (i < len(d)) { store(element(d, i), read(element(s, i))); continue(i + usize(1)); } else { return unit; } } else { return unit; } } }
fn grow(v: Vec, m: usize) -> Vec { match try_heap_array<u8>(m) { None => { v }, Some(b) => { let Vec { buf, n } = v; loan_write(b) { |w| loan_read(buf) { |r| copy(array_span(w), array_span(r)) } }; release_heap(buf); release_heap(b); Vec { buf: b, n: n } }, } }
fn main() -> unit {
let b = match try_heap_array<u8>(usize(2)) { None => { return unit; }, Some(g) => { g }, };
loan_write(b) { |w| store(element(array_span(w), usize(1)), u8(4)) };
let v = Vec { buf: b, n: usize(2) }; let g = grow(v, usize(8));
let Vec { buf, n } = g; let x = loan_read(buf) { |r| let s = array_span(r); if (usize(1) < len(s)) { read(element(s, usize(1))) } else { u8(0) } }; assert(x == u8(4)); release_heap(buf);
 unit }
