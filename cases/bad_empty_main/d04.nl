fn choose(a: HeapArray<u8>, b: HeapArray<u8>, first: bool) -> HeapArray<u8> {
    let got = if (first) { a } else { b };
    release_heap(b);
    got
}
fn main() -> unit { unit }
