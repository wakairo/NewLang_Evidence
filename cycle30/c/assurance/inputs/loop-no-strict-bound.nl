fn pick(a: HeapArray<u8>, i: usize) -> u8 { let x = loan_read(a) { |r| let s = array_span(r); loop (k = usize(0), t = u8(0)) { if (k <= len(s)) { let v = read(element(s, k)); continue(k + usize(1), v); } else { break t; } } }; release_heap(a); x }
fn main() -> unit { match try_heap_array<u8>(usize(8)) { None => { unit }, Some(a) => { let x = pick(a, usize(3)); unit }, } }
