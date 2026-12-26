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
fn header(x: u8) -> Array<u8,4> {
    Array<u8,4>{u8(1), x, u8(3), u8(4)}
}
fn build(x: u8) -> Option<HeapArray<u8>> {
    let h = header(x);
    match try_heap_array<u8>(usize(6)) {
        None => { Option<HeapArray<u8>>::None },
        Some(d) => {
            loan_write(d) { |w|
                loan_read(h) { |r|
                    let to = array_span(w);
                    copy_elements(subspan(to, usize(2), usize(4)), array_span(r))
                }
            };
            Option<HeapArray<u8>>::Some(d)
        },
    }
}
fn finish(d: HeapArray<u8>) -> usize {
    let t = loan_read(d) { |r| total(array_span(r)) };
    release_heap(d);
    t
}
export(c) fn run(nonnull s: span<read,u8>, x: u8) -> usize {
    match build(x) {
        None => { usize(4242) },
        Some(d) => {
            let first = loan_read(d) { |r| let t = array_span(r); if (usize(3) <= len(t)) { total(subspan(t, usize(0), usize(3))) } else { usize(0) } };
            let all = finish(d);
            let scaled = if (first <= usize(1000)) { first * usize(1000) } else { usize(0) };
            add_cap(scaled, all)
        },
    }
}
