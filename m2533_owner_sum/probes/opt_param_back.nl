fn give(b: HeapArray<u8>, ok: bool) -> Option<HeapArray<u8>> { if (ok) { release_heap(b); Option<HeapArray<u8>>::None } else { Option<HeapArray<u8>>::Some(b) } }
fn f(ok: bool) -> unit { match try_heap_array<u8>(usize(4)) { None => { unit }, Some(b) => { let r = give(b, ok); match r { None => { unit }, Some(d) => { release_heap(d) }, } }, } }
fn main() -> unit { unit }
