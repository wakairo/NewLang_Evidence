fn get(s: span<read,u8>, i: usize) -> u8 {
    if (i < len(s)) { read(element(s, i)) } else { u8(0) }
}
fn wrap(d: HeapArray<u8>, keep: bool) -> Option<HeapArray<u8>> {
    if (keep) { Option<HeapArray<u8>>::Some(d) } else {
        release_heap(d);
        Option<HeapArray<u8>>::None
    }
}
fn work(d: HeapArray<u8>, x: u8) -> usize {
    wrap(d, false);
    usize(x)
}
fn main() -> unit { unit }
