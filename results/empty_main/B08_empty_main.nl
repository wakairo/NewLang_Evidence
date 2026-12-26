fn work(d: HeapArray<u8>, x: u8) -> Option<HeapArray<u8>> {
    release_heap(d);
    if (x == u8(0)) { return Option<HeapArray<u8>>::None; } else { return Option<HeapArray<u8>>::Some(d); }
}
fn main() -> unit { unit }
