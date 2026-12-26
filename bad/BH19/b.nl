fn close_it(s: span<write,u8>) -> unit {
    release_heap(s)
}
fn bad(d: HeapArray<u8>, ready: bool) -> bool {
    loan_write(d) { |w| close_it(array_span(w)) };
    release_heap(d);
    true
}
fn main() -> unit {
    match try_heap_array<u8>(usize(5)) {
        None => { },
        Some(b) => {
            let r = bad(b, false);
        },
    }
}
