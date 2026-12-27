struct Text { data: HeapArray<u8>, used: usize }
fn grow(t: ref<write,Text>, n: usize) -> bool {
    match try_heap_array<u8>(n) {
        None => { false },
        Some(big) => { release_heap(replace(t@data, big)); true },
    }
}
