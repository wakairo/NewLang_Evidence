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
    if (ready) {
        let n = loan_read(d) { |r| len(array_span(r)) };
        release_heap(d);
        Sent::Done(n)
    } else {
        Sent::Refused(d)
    }
}
fn relay(d: HeapArray<u8>, ready: bool) -> Sent {
    match send(d, ready) {
        Done(n) => { Sent::Done(n) },
        Refused(h) => { Sent::Refused(h) },
    }
}
fn settle(d: HeapArray<u8>, ready: bool) -> usize {
    match relay(d, ready) {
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
