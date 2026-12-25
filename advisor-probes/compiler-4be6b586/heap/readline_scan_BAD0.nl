fn find(s: span<read,u8>, x: u8) -> Option<usize> { loop (i = usize(0)) { if (i < len(s)) { let v = read(element(s, i)); if (v == x) { return Option<usize>::Some(i); } else { unit }; continue(i + usize(1)); } else { return Option<usize>::None; } } }
fn copy(d: span<write,u8>, s: span<read,u8>) -> unit { loop (i = usize(0)) { if (i < len(s)) { if (i < len(d)) { store(element(d, i), read(element(s, i))); continue(i + usize(1)); } else { return unit; } } else { return unit; } } }
fn line(s: span<read,u8>) -> Option<HeapArray<u8>> { match find(s, u8(10)) { None => { Option<HeapArray<u8>>::None }, Some(n) => { if (n > usize(9)) { return Option<HeapArray<u8>>::None; } else { unit }; match try_heap_array<u8>(n) { None => { Option<HeapArray<u8>>::None }, Some(b) => { loan_write(b) { |w| copy(array_span(w), subspan(s, usize(0), n)) }; Option<HeapArray<u8>>::Some(b) }, } }, } }
fn main() -> unit {
let a = Array<u8,4>{u8(65), u8(66), u8(10), u8(67)}; let r = loan_read(a) { |x| line(array_span(x)) }; match r { None => { unit }, Some(b) => { let n = loan_read(b) { |x| len(array_span(x)) }; assert(n == usize(2)); release_heap(b) }, };
 unit }
