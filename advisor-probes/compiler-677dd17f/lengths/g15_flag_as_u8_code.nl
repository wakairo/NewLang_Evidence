struct Grown { data: HeapArray<u8>, st: u8 }
fn grow(old: HeapArray<u8>, want: usize) -> Grown { match try_heap_array<u8>(want) { None => { Grown { data: old, st: u8(0) } }, Some(fresh) => { release_heap(old); Grown { data: fresh, st: u8(1) } }, } }
fn main() -> unit { match try_heap_array<u8>(usize(4)) { None => { unit }, Some(a) => { let Grown { data, st } = grow(a, usize(8)); let x = loan_read(data) { |r| let s = array_span(r); if (st == u8(1)) { read(element(s, usize(6))) } else { u8(0) } }; release_heap(data) }, } }
