fn mk(n: usize) -> Option<HeapArray<u8>> { try_heap_array<u8>(n) }
fn two(n: usize) -> bool {
    match mk(n) {
        None => { false },
        Some(a) => { release_heap(a); true },
    }
}
fn main() -> unit { let b = two(usize(4)); let c = two(usize(5)); }
