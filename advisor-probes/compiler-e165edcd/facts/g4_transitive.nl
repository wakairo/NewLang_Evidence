fn pick(a: HeapArray<u8>, i: usize) -> u8 { let x = loan_read(a) { |r| let s = array_span(r); let k = usize(5); if (i < k && k <= len(s)) { read(element(s, i)) } else { u8(0) } }; release_heap(a); x }
fn main() -> unit { match try_heap_array<u8>(usize(8)) { None => { unit }, Some(a) => { let x = pick(a, usize(3)); unit }, } }
