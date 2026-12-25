fn copy(d: span<write,u8>, s: span<read,u8>) -> unit { loop (i = usize(0)) { if (i < len(s)) { if (i < len(d)) { store(element(d, i), read(element(s, i))); continue(i + usize(1)); } else { return unit; } } else { return unit; } } }
fn concat(a: span<read,u8>, b: span<read,u8>) -> Option<HeapArray<u8>> { let n = len(a); let m = len(b); if (n > usize(1000000)) { return Option<HeapArray<u8>>::None; } else { unit }; if (m > usize(1000000)) { return Option<HeapArray<u8>>::None; } else { unit }; let t = n + m;
 match try_heap_array<u8>(t) { None => { Option<HeapArray<u8>>::None }, Some(o) => { loan_write(o) { |w| let d = array_span(w); copy(subspan(d, usize(0), n), a); copy(subspan(d, m, n + usize(1)), b) }; Option<HeapArray<u8>>::Some(o) }, } }
fn main() -> unit {
let a = Array<u8,3>{u8(7), u8(8), u8(9)}; let c = Array<u8,2>{u8(1), u8(2)};
let r = loan_read(a) { |x| loan_read(c) { |y| concat(array_span(x), array_span(y)) } };
match r { None => { unit }, Some(b) => { let v = loan_read(b) { |x| let s = array_span(x); if (usize(4) < len(s)) { read(element(s, usize(4))) } else { u8(0) } }; assert(v == u8(2)); release_heap(b) }, };
 unit }
