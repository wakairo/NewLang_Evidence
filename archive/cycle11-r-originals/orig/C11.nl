fn once(b: HeapArray<u8>, flag: bool) -> u8 {
    release_heap(b);
    if (flag) { release_heap(b); u8(1) } else { u8(0) }
}

fn main() -> unit {
    match try_heap_array<u8>(usize(4)) {
        None => { unit },
        Some(b) => { let v = once(b, true); unit },
    }
}
