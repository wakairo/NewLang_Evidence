fn mk(n: usize, k: u8) -> Option<HeapArray<u8>> {
    if (k == u8(0)) { try_heap_array<u8>(n) } else { mk(n, k - u8(1)) }
}
fn main() -> unit {
    match mk(usize(4), u8(2)) {
        None => { unit },
        Some(a) => { release_heap(a) },
    }
}
