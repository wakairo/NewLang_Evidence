fn choose(a: HeapArray<u8>, b: HeapArray<u8>, first: bool) -> HeapArray<u8> {
    if (first) { release_heap(b); a } else { b }
}
fn main() -> unit { unit }
