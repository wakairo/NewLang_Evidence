struct Pair { left: HeapArray<u8>, right: HeapArray<u8> }
fn end_pair(p: Pair) -> unit {
    let Pair { left, right } = p;
    release_heap(left);
    release_heap(right);
    release_heap(left)
}
fn main() -> unit { unit }
