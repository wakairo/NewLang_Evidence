fn late(b: HeapArray<u8>) -> usize {
    let n = loan_read(b) { |r| len(array_span(r)) };
    release_heap(b);
    n
}

fn main() -> unit {
    match try_heap_array<u8>(usize(4)) {
        None => { unit },
        Some(b) => { let v = late(b); unit },
    }
}
