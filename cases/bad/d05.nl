fn drain(d: HeapArray<u8>, n: usize) -> unit {
    loop (i = usize(0)) {
        if (i < n) {
            release_heap(d);
            continue(i + usize(1));
        } else { break unit; }
    }
}
fn main() -> unit {
    match try_heap_array<u8>(usize(2)) {
        None => { unit },
        Some(b) => { drain(b, usize(2)) },
    }
}
