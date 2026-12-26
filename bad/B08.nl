fn work(d: HeapArray<u8>, x: u8) -> Option<HeapArray<u8>> {
    release_heap(d);
    if (x == u8(0)) { return Option<HeapArray<u8>>::None; } else { return Option<HeapArray<u8>>::Some(d); }
}
fn main() -> unit {
    match try_heap_array<u8>(usize(4)) {
        None => { unit },
        Some(d) => {
            match work(d, u8(7)) {
                None => { unit },
                Some(e) => { release_heap(e) },
            }
        },
    }
}
