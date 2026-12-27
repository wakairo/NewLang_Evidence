fn choose(a: HeapArray<u8>, b: HeapArray<u8>, first: bool) -> HeapArray<u8> {
    if (first) { release_heap(b); a } else { b }
}
fn main() -> unit {
    match try_heap_array<u8>(usize(2)) {
        None => { unit },
        Some(a) => {
            match try_heap_array<u8>(usize(3)) {
                None => { release_heap(a) },
                Some(b) => { release_heap(choose(a, b, false)) },
            }
        },
    }
}
