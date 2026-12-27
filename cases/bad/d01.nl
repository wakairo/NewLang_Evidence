fn finish(d: HeapArray<u8>, early: bool) -> unit {
    if (early) { release_heap(d) } else { unit };
    release_heap(d)
}
fn main() -> unit {
    match try_heap_array<u8>(usize(2)) {
        None => { unit },
        Some(b) => { finish(b, true) },
    }
}
