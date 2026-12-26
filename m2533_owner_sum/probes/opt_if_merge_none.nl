fn f(c: bool) -> Option<HeapArray<u8>> { if (c) { try_heap_array<u8>(usize(4)) } else { Option<HeapArray<u8>>::None } }
fn main() -> unit { unit }
