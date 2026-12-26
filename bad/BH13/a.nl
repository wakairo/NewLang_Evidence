fn make(n: usize) -> Option<HeapArray<u8>> { try_heap_array<u8>(n) }
fn bad(n: usize) -> bool {
    match make(n) {
        None => {
            release_heap(b);
            false
        },
        Some(b) => {
            release_heap(b);
            true
        },
    }
}
fn main() -> unit {
    let r = bad(usize(3));
}
