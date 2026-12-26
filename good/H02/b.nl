fn size_of(d: HeapArray<u8>) -> usize {
    let n = loan_read(d) { |r| len(array_span(r)) };
    release_heap(d);
    n
}
fn tag(n: usize) -> usize {
    if (n < usize(1000)) { n + usize(1000) } else { n }
}
sum Sent { Done(usize), Refused(HeapArray<u8>), }
fn send(d: HeapArray<u8>, ready: bool) -> Sent {
    if (ready) { } else { return Sent::Refused(d); };
    let n = loan_read(d) { |r| len(array_span(r)) };
    release_heap(d);
    Sent::Done(n)
}
fn settle(d: HeapArray<u8>, ready: bool) -> usize {
    match send(d, ready) {
        Done(n) => { n },
        Refused(h) => { tag(size_of(h)) },
    }
}
export(c) fn go(n: usize, ready: bool) -> usize {
    match try_heap_array<u8>(n) {
        None => { usize(7777) },
        Some(d) => { settle(d, ready) },
    }
}
