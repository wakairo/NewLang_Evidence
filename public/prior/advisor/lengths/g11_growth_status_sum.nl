sum Why { Grew, Same, Failed, }
struct Grown { data: HeapArray<u8>, why: Why }
fn grow(old: HeapArray<u8>, want: usize) -> Grown { if (want <= usize(4)) { return Grown { data: old, why: Why::Same }; } else { unit }; match try_heap_array<u8>(want) { None => { Grown { data: old, why: Why::Failed } }, Some(fresh) => { release_heap(old); Grown { data: fresh, why: Why::Grew } }, } }
fn main() -> unit { match try_heap_array<u8>(usize(4)) { None => { unit }, Some(a) => { let Grown { data, why } = grow(a, usize(8)); let x = loan_read(data) { |r| let s = array_span(r); match why { Grew => { read(element(s, usize(6))) }, Same => { u8(0) }, Failed => { read(element(s, usize(3))) }, } }; release_heap(data) }, } }
