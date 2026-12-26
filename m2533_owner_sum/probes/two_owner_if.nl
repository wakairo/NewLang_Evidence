fn pick(a: HeapArray<u8>, b: HeapArray<u8>, c: bool) -> HeapArray<u8> { if (c) { release_heap(b); a } else { release_heap(a); b } }
fn main() -> unit { unit }
