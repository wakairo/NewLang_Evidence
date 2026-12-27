fn finish(d: HeapArray<u8>, early: bool) -> unit {
    if (early) { release_heap(d) } else { unit };
    release_heap(d)
}
fn main() -> unit { unit }
