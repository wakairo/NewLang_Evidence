sum Sent { Done(usize), Refused(HeapArray<u8>), }
fn send(d: HeapArray<u8>, ready: bool) -> Sent {
    if (ready) {
        let n = loan_read(d) { |r| len(array_span(r)) };
        release_heap(d);
        Sent::Done(n)
    } else { Sent::Refused(d) }
}
fn bad(d: HeapArray<u8>, ready: bool) -> bool {
    match send(d, ready) {
        Done(n) => { true },
        Refused(h) => {
            false
        },
    }
}
fn main() -> unit { unit }
