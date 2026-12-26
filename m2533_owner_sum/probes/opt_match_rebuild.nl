fn f() -> Option<HeapArray<u8>> { match try_heap_array<u8>(usize(4)) { None => { Option<HeapArray<u8>>::None }, Some(b) => { Option<HeapArray<u8>>::Some(b) }, } }
fn main() -> unit { unit }
