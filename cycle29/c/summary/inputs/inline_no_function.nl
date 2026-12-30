struct Grown { data: HeapArray<u8>, ok: bool }
fn main() -> unit { match try_heap_array<u8>(usize(4)) { None => { unit }, Some(a) => {
let g = match try_heap_array<u8>(usize(8)) { None => { Grown { data: a, ok: false } }, Some(fresh) => { release_heap(a); Grown { data: fresh, ok: true } }, };
 let Grown { data, ok } = g; let x = loan_read(data) { |r| let s = array_span(r); if (ok) { read(element(s, usize(6))) } else { u8(0) } }; release_heap(data)
}, } }
