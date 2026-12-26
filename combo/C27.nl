extern(c) type Handle;
unchecked extern(c) fn handle_fill(h: ref<write,Handle>, to: span<write,u8>) -> usize;
fn add_cap(a: usize, b: usize) -> usize {
    if (a <= usize(1000000)) {
        if (b <= usize(1000000)) { a + b } else { usize(999999999) }
    } else { usize(999999999) }
}
fn total(s: span<read,u8>) -> usize {
    loop (i = usize(0), acc = usize(0)) {
        if (i < len(s)) {
            if (acc <= usize(1000000)) {
                let v = read(element(s, i));
                continue(i + usize(1), acc + usize(v));
            } else { return acc; }
        } else { return acc; }
    }
}
fn finish(d: HeapArray<u8>) -> usize {
    let t = loan_read(d) { |r| total(array_span(r)) };
    release_heap(d);
    t
}
fn pull(h: ref<write,Handle>, want: usize) -> Option<HeapArray<u8>> {
    match try_heap_array<u8>(want) {
        None => { Option<HeapArray<u8>>::None },
        Some(d) => {
            let n = loan_write(d) { |w| handle_fill(h, array_span(w)) };
            if (n == want) { Option<HeapArray<u8>>::Some(d) } else {
                release_heap(d);
                Option<HeapArray<u8>>::None
            }
        },
    }
}
export(c) fn pull_total(nonnull h: ref<write,Handle>, want: usize) -> usize {
    match pull(h, want) {
        None => { usize(7777) },
        Some(d) => { finish(d) },
    }
}
