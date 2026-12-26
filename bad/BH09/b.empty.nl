sum Sent { Done(usize), Refused(HeapArray<u8>), }
fn send(d: HeapArray<u8>, ready: bool) -> Sent {
    if (ready) {
        let n = loan_read(d) { |r| len(array_span(r)) };
        release_heap(d);
        Sent::Done(n)
    } else { Sent::Refused(d) }
}
fn bad(d: HeapArray<u8>, ready: bool) -> bool {
    if (ready) {
        match send(d, ready) {
            Done(n) => { },
            Refused(h) => { release_heap(h); },
        };
    } else { };
    true
}
fn main() -> unit { unit }
