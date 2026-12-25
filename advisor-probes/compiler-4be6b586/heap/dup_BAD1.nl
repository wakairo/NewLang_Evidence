fn copy(d: span<write,u8>, s: span<read,u8>) -> unit { loop (i = usize(0)) { if (i < len(s)) { if (i < len(d)) { store(element(d, i), read(element(s, i))); continue(i + usize(1)); } else { return unit; } } else { return unit; } } }
fn dup(s: span<read,u8>) -> Option<HeapArray<u8>> { match try_heap_array<u8>(len(s)) { None => { Option<HeapArray<u8>>::None }, Some(b) => { loan_write(b) { |w| copy(array_span(w), s) }; release_heap(b); Option<HeapArray<u8>>::Some(b) }, } }
fn main() -> unit {
let a = Array<u8,3>{u8(7), u8(8), u8(9)};
let r = loan_read(a) { |x| dup(array_span(x)) };
match r { None => { unit }, Some(b) => { let v = loan_read(b) { |x| let s = array_span(x); if (usize(2) < len(s)) { read(element(s, usize(2))) } else { u8(0) } }; assert(v == u8(9)); release_heap(b) }, };
 unit }
