fn size_of(d: HeapArray<u8>) -> usize {
    let n = loan_read(d) { |r| len(array_span(r)) };
    release_heap(d);
    n
}
fn tag(n: usize) -> usize {
    if (n < usize(1000)) { n + usize(1000) } else { n }
}
fn send(d: HeapArray<u8>, turn: u8, need: u8) -> Option<HeapArray<u8>> {
    if (turn >= need) {
        release_heap(d);
        Option<HeapArray<u8>>::None
    } else { Option<HeapArray<u8>>::Some(d) }
}
fn twice(d: HeapArray<u8>, need: u8) -> usize {
    let n = loan_read(d) { |r| len(array_span(r)) };
    let back = match send(d, u8(1), need) {
        None => { return n; },
        Some(h) => { h },
    };
    match send(back, u8(2), need) {
        None => { tag(n) },
        Some(last) => {
            release_heap(last);
            usize(9)
        },
    }
}
export(c) fn go(n: usize, need: u8) -> usize {
    match try_heap_array<u8>(n) {
        None => { usize(7777) },
        Some(d) => { twice(d, need) },
    }
}
