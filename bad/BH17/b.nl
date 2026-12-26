fn send(d: HeapArray<u8>, ready: bool) -> Option<HeapArray<u8>> {
    if (ready) {
        release_heap(d);
        Option<HeapArray<u8>>::None
    } else { Option<HeapArray<u8>>::Some(d) }
}
fn bad(d: HeapArray<u8>, ready: bool) -> bool {
    loop (i = u8(0)) {
        if (i < u8(3)) {
            match send(d, ready) {
                None => { return true; },
                Some(h) => { release_heap(h); },
            };
            continue(i + u8(1));
        } else { return false; }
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
