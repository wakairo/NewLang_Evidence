struct Unsent { data: HeapArray<u8>, code: usize }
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
fn load(s: span<read,u8>) -> Option<HeapArray<u8>> {
    match try_heap_array<u8>(len(s)) {
        None => { Option<HeapArray<u8>>::None },
        Some(d) => {
            loan_write(d) { |w| copy_elements(array_span(w), s) };
            Option<HeapArray<u8>>::Some(d)
        },
    }
}
fn finish(d: HeapArray<u8>) -> usize {
    let t = loan_read(d) { |r| total(array_span(r)) };
    release_heap(d);
    t
}
fn choose(a: HeapArray<u8>, b: HeapArray<u8>, first: bool) -> Unsent {
    let one = if (first) {
        release_heap(b);
        a
    } else {
        release_heap(a);
        b
    };
    let n = loan_read(one) { |r| len(array_span(r)) };
    Unsent { code: n, data: one }
}
export(c) fn run(nonnull s: span<read,u8>, x: u8) -> usize {
    match load(s) {
        None => { usize(4242) },
        Some(a) => {
            match try_heap_array<u8>(usize(x)) {
                None => {
                    release_heap(a);
                    usize(4343)
                },
                Some(b) => {
                    let Unsent { data: kept, code } = choose(a, b, len(s) >= usize(x));
                    add_cap(finish(kept), if (code <= usize(1000)) { code * usize(10000) } else { usize(0) })
                },
            }
        },
    }
}
