struct Grown { data: HeapArray<u16>, ok: bool }
fn grow(old: HeapArray<u16>, want: usize) -> Grown { match try_heap_array<u16>(want) { None => { Grown { data: old, ok: false } }, Some(fresh) => { release_heap(old); Grown { data: fresh, ok: true } }, } }
fn main() -> unit { match try_heap_array<u16>(usize(4)) { None => { unit }, Some(a) => { let Grown { data, ok } = grow(a, usize(8)); let x = loan_read(data) { |r| let s = array_span(r); if (ok) { read(element(s, usize(6))) } else { u16(0) } }; release_heap(data) }, } }
