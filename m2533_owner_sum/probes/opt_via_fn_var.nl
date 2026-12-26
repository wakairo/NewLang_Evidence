fn g() -> Option<HeapArray<u8>> { try_heap_array<u8>(usize(4)) }
fn f() -> unit { let r = g(); let q = r; match q { None => { unit }, Some(b) => { release_heap(b) }, } }
fn main() -> unit { unit }
