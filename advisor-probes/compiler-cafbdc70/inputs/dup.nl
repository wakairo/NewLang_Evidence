export(c) fn cmp(nonnull s: span<read,u8>) -> u32 {
    match dup(s) { None => { u32(0) }, Some(h) => { let n = loan_read(h) { |r| len(array_span(r)) }; release_heap(h); if (n > usize(0)) { u32(1) } else { u32(2) } }, }
}
fn dup(s: span<read,u8>) -> Option<HeapArray<u8>> {
    match try_heap_array<u8>(len(s)) { None => { Option<HeapArray<u8>>::None }, Some(h) => {
        loan_write(h) { |r| copy_elements(array_span(r), s); };
        Option<HeapArray<u8>>::Some(h) }, }
}
