fn size(d: HeapArray<u8>) -> usize {
    release_heap(d);
    loan_read(d) { |r| len(array_span(r)) }
}
fn main() -> unit {
    match try_heap_array<u8>(usize(2)) {
        None => { unit },
        Some(b) => { let n = size(b); assert(n == usize(2)); },
    }
}
