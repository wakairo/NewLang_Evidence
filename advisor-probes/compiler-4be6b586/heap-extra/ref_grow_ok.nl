struct Vec { buf: HeapArray<u8>, n: usize }
fn copy(d: span<write,u8>, s: span<read,u8>) -> unit { loop (i = usize(0)) { if (i < len(s)) { if (i < len(d)) { store(element(d, i), read(element(s, i))); continue(i + usize(1)); } else { return unit; } } else { return unit; } } }
fn push(v: Vec, x: u8) -> Vec { let at = v@n; let cap = loan_read(v) { |r| len(array_span(r@buf)) };
 if (at < cap) { loan_write(v) { |w| let s = array_span(w@buf); if (at < len(s)) { store(element(s, at), x); store(w@n, at + usize(1)) } else { unit } }; return v; } else { unit };
 if (cap > usize(100000)) { return v; } else { unit };
 let more = cap * usize(2);
 match try_heap_array<u8>(more + usize(1)) { None => { v }, Some(b) => { let Vec { buf, n } = v; loan_write(b) { |w| loan_read(buf) { |r| copy(array_span(w), array_span(r)) } }; release_heap(buf); loan_write(b) { |w| let s = array_span(w); if (n < len(s)) { store(element(s, n), x) } else { unit } }; if (n < usize(1000000)) { Vec { buf: b, n: n + usize(1) } } else { Vec { buf: b, n: n } } }, } }
fn grow(v: ref<write,Vec>, b: HeapArray<u8>) -> unit { let old = replace(v@buf, b); release_heap(old) }
fn main() -> unit { let b = match try_heap_array<u8>(usize(1)) { None => { return unit; }, Some(g) => { g }, };
let c = match try_heap_array<u8>(usize(1)) { None => { release_heap(b); return unit; }, Some(g) => { g }, };
let v = Vec { buf: b, n: usize(0) }; loan_write(v) { |w| grow(w, c) }; let Vec { buf, n } = v; release_heap(buf); unit }
