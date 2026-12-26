unchecked extern(c) fn x_join(dst: span<write,u8>, a: span<read,u8>, b: Option<span<read,u8>>) -> usize;
unchecked extern(c) fn x_sum(s: span<read,u8>) -> u32;
fn finish(d: HeapArray<u8>) -> u32 {
    let t = loan_read(d) { |r| x_sum(array_span(r)) };
    release_heap(d);
    t
}
sum Out { Made(HeapArray<u8>), Lost, }
fn lend(d: span<write,u8>, a: span<read,u8>, b: Option<span<read,u8>>) -> usize { x_join(d, a, b) }
fn joined(a: HeapArray<u8>, n: usize) -> Out {
    let d = match try_heap_array<u8>(n) {
        None => {
            release_heap(a);
            return Out::Lost;
        },
        Some(x) => { x },
    };
    let k = loan_read(a) { |r| loan_write(d) { |w| lend(array_span(w), array_span(r), Option<span<read,u8>>::None) } };
    release_heap(a);
    return Out::Made(d);
}
export(c) fn go(n: usize) -> u32 {
    let a = match try_heap_array<u8>(usize(2)) {
        None => { return u32(1111); },
        Some(x) => { x },
    };
    loan_write(a) { |w|
        let s = array_span(w);
        store(element(s, usize(1)), u8(40));
    };
    let o = joined(a, n);
    match o {
        Lost => { u32(2222) },
        Made(d) => { finish(d) },
    }
}
