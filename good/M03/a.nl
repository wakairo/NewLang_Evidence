unchecked extern(c) fn x_join(dst: span<write,u8>, a: span<read,u8>, b: Option<span<read,u8>>) -> usize;
unchecked extern(c) fn x_sum(s: span<read,u8>) -> u32;
fn finish(d: HeapArray<u8>) -> u32 {
    let t = loan_read(d) { |r| x_sum(array_span(r)) };
    release_heap(d);
    t
}
fn joined(a: HeapArray<u8>, n: usize) -> Option<HeapArray<u8>> {
    match try_heap_array<u8>(n) {
        None => {
            release_heap(a);
            Option<HeapArray<u8>>::None
        },
        Some(d) => {
            loan_write(d) { |w| loan_read(a) { |r| x_join(array_span(w), array_span(r), Option<span<read,u8>>::None) } };
            release_heap(a);
            Option<HeapArray<u8>>::Some(d)
        },
    }
}
export(c) fn go(n: usize) -> u32 {
    match try_heap_array<u8>(usize(2)) {
        None => { u32(1111) },
        Some(a) => {
            loan_write(a) { |w| store(element(array_span(w), usize(1)), u8(40)) };
            match joined(a, n) {
                None => { u32(2222) },
                Some(d) => { finish(d) },
            }
        },
    }
}
