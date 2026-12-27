fn grow(d: HeapArray<u8>, n: usize) -> Option<HeapArray<u8>> {
    match try_heap_array<u8>(n) {
        None => { Option<HeapArray<u8>>::None },
        Some(e) => { release_heap(d); Option<HeapArray<u8>>::Some(e) },
    }
}
fn main() -> unit { unit }
