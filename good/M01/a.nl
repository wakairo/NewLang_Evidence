unchecked extern(c) fn x_fill(s: span<write,u8>, k: u8) -> i32;
unchecked extern(c) fn x_sum(s: span<read,u8>) -> u32;
fn finish(d: HeapArray<u8>) -> u32 {
    let t = loan_read(d) { |r| x_sum(array_span(r)) };
    release_heap(d);
    t
}
fn stage(o: Option<HeapArray<u8>>, k: u8) -> Option<HeapArray<u8>> {
    match o {
        None => { Option<HeapArray<u8>>::None },
        Some(b) => {
            loan_write(b) { |w| x_fill(array_span(w), k) };
            Option<HeapArray<u8>>::Some(b)
        },
    }
}
export(c) fn go(n: usize, k: u8) -> u32 {
    match stage(try_heap_array<u8>(n), k) {
        None => { u32(7777) },
        Some(d) => { finish(d) },
    }
}
