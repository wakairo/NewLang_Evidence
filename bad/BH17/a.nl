sum Sent { Done(usize), Refused(HeapArray<u8>), }
fn send(d: HeapArray<u8>, ready: bool) -> Sent {
    if (ready) {
        let n = loan_read(d) { |r| len(array_span(r)) };
        release_heap(d);
        Sent::Done(n)
    } else { Sent::Refused(d) }
}
fn bad(d: HeapArray<u8>, ready: bool) -> bool {
    loop (i = u8(0)) {
        if (i < u8(3)) {
            match send(d, ready) {
                Done(n) => { return true; },
                Refused(h) => { release_heap(h); },
            };
            continue(i + u8(1));
        } else { return false; }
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
