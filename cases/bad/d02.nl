struct Pair { left: HeapArray<u8>, right: HeapArray<u8> }
fn end_pair(p: Pair) -> unit {
    let Pair { left, right } = p;
    release_heap(left);
    release_heap(right);
    release_heap(left)
}
fn main() -> unit {
    match try_heap_array<u8>(usize(2)) {
        None => { unit },
        Some(a) => {
            match try_heap_array<u8>(usize(3)) {
                None => { release_heap(a) },
                Some(b) => { end_pair(Pair { left: a, right: b }) },
            }
        },
    }
}
