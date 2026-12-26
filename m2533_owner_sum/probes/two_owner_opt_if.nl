fn pick(a: HeapArray<u8>, b: HeapArray<u8>, c: bool) -> Option<HeapArray<u8>> { if (c) { release_heap(b); Option<HeapArray<u8>>::Some(a) } else { release_heap(a); Option<HeapArray<u8>>::Some(b) } }
fn main() -> unit { unit }
