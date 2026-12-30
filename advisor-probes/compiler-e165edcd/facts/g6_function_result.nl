fn cap(i: usize) -> usize { if (i < usize(8)) { i } else { usize(7) } }
fn pick(a: HeapArray<u8>, i: usize) -> u8 { let x = loan_read(a) { |r| let s = array_span(r); let k = cap(i); if (len(s) == usize(8)) { read(element(s, k)) } else { u8(0) } }; release_heap(a); x }
fn main() -> unit { match try_heap_array<u8>(usize(8)) { None => { unit }, Some(a) => { let x = pick(a, usize(3)); unit }, } }
