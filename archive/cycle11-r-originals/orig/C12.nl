fn late(b: HeapArray<u8>) -> usize {
    release_heap(b);
    loan_read(b) { |r| len(array_span(r)) }
}

fn main() -> unit {
    match try_heap_array<u8>(usize(4)) {
        None => { unit },
        Some(b) => { let v = late(b); unit },
    }
}
