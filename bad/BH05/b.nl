fn send(d: HeapArray<u8>, ready: bool) -> Option<HeapArray<u8>> {
    if (ready) {
        release_heap(d);
        Option<HeapArray<u8>>::None
    } else { Option<HeapArray<u8>>::Some(d) }
}
fn bad(d: HeapArray<u8>, ready: bool) -> bool {
    match send(d, ready) {
        None => {
            release_heap(d);
            true
        },
        Some(h) => {
            release_heap(h);
            false
        },
    }
}
fn main() -> unit {
    match try_heap_array<u8>(usize(5)) {
        None => { },
        Some(b) => {
            let r = bad(b, false);
        },
    }
}
