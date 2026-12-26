struct Unsent { data: HeapArray<u8>, code: i32 }
fn send(d: HeapArray<u8>, ready: bool) -> Option<HeapArray<u8>> {
    if (ready) {
        let n = loan_read(d) { |r| len(array_span(r)) };
        release_heap(d);
        Option<HeapArray<u8>>::None
    } else {
        let u = Unsent { data: d, code: i32(11) };
        let Unsent { data, code } = u;
        Option<HeapArray<u8>>::Some(data)
    }
}
fn send_or_drop(d: HeapArray<u8>, ready: bool) -> bool {
    match send(d, ready) {
        None => { release_heap(d); true },
        Some(data) => { release_heap(data); false },
    }
}
fn main() -> unit { unit }
