sum Sent { Done(usize), Refused(HeapArray<u8>), }
fn send(d: HeapArray<u8>, ready: bool) -> Sent {
    if (ready) {
        let n = loan_read(d) { |r| len(array_span(r)) };
        release_heap(d);
        Sent::Done(n)
    } else { Sent::Refused(d) }
}
fn bad(d: HeapArray<u8>, ready: bool) -> bool {
    match try_heap_array<u8>(usize(3)) {
        None => {
            release_heap(d);
            false
        },
        Some(e) => {
            let back = match send(d, ready) {
                Done(n) => { return true; },
                Refused(h) => { h },
            };
            release_heap(back);
            release_heap(e);
            false
        },
    }
}
fn main() -> unit {
    match try_heap_array<u8>(usize(5)) {
        None => { },
        Some(b) => {
            let r = bad(b, false);
        },
    }
}
