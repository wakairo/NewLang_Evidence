fn keep_or_end(d: HeapArray<u8>, keep: bool) -> Option<HeapArray<u8>> {
    if (keep) { Option<HeapArray<u8>>::Some(d) } else {
        release_heap(d);
        Option<HeapArray<u8>>::None
    }
}
fn run(d: HeapArray<u8>, keep: bool) -> unit {
    match keep_or_end(d, keep) {
        Some(e) => { release_heap(e) },
        None => { release_heap(d) },
    }
}
fn main() -> unit {
    match try_heap_array<u8>(usize(2)) {
        None => { unit },
        Some(b) => { run(b, false) },
    }
}
