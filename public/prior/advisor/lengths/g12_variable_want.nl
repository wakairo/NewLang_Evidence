struct Grown { data: HeapArray<u8>, ok: bool }
fn grow(old: HeapArray<u8>, want: usize) -> Grown { match try_heap_array<u8>(want) { None => { Grown { data: old, ok: false } }, Some(fresh) => { release_heap(old); Grown { data: fresh, ok: true } }, } }
fn use_it(want: usize) -> unit { match try_heap_array<u8>(usize(4)) { None => { unit }, Some(a) => { let Grown { data, ok } = grow(a, want); let x = loan_read(data) { |r| let s = array_span(r); if (ok) { if (usize(6) < want) { read(element(s, usize(6))) } else { u8(0) } } else { u8(0) } }; release_heap(data) }, } }
fn main() -> unit { use_it(usize(8)) }
