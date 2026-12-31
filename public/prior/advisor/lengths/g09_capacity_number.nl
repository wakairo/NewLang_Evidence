struct Grown { data: HeapArray<u8>, cap: usize }
fn grow(old: HeapArray<u8>) -> Grown { match try_heap_array<u8>(usize(8)) { None => { Grown { data: old, cap: usize(4) } }, Some(fresh) => { release_heap(old); Grown { data: fresh, cap: usize(8) } }, } }
fn main() -> unit { match try_heap_array<u8>(usize(4)) { None => { unit }, Some(a) => { let Grown { data, cap } = grow(a); let x = loan_read(data) { |r| let s = array_span(r); if (usize(6) < cap) { read(element(s, usize(6))) } else { u8(0) } }; release_heap(data) }, } }
