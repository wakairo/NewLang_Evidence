fn size(d: HeapArray<u8>) -> usize {
    release_heap(d);
    loan_read(d) { |r| len(array_span(r)) }
}
fn main() -> unit { unit }
