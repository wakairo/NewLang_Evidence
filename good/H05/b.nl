fn size_of(d: HeapArray<u8>) -> usize {
    let n = loan_read(d) { |r| len(array_span(r)) };
    release_heap(d);
    n
}
fn tag(n: usize) -> usize {
    if (n < usize(1000)) { n + usize(1000) } else { n }
}
fn send(d: HeapArray<u8>, ready: bool) -> Option<HeapArray<u8>> {
    if (ready) {
        release_heap(d);
        Option<HeapArray<u8>>::None
    } else {
        Option<HeapArray<u8>>::Some(d)
    }
}
fn settle(d: HeapArray<u8>, ready: bool) -> usize {
    let n = loan_read(d) { |r| len(array_span(r)) };
    match send(d, ready) {
        None => { n },
        Some(h) => { tag(size_of(h)) },
    }
}
export(c) fn go(n: usize, ready: bool) -> usize {
    match try_heap_array<u8>(n) {
        None => { usize(7777) },
        Some(d) => { settle(d, ready) },
    }
}
