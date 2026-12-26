fn add_cap(a: usize, b: usize) -> usize {
    if (a <= usize(1000000)) {
        if (b <= usize(1000000)) { a + b } else { usize(999999999) }
    } else { usize(999999999) }
}
fn get(s: span<read,u8>, i: usize) -> u8 {
    if (i < len(s)) { read(element(s, i)) } else { u8(0) }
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
fn put(s: span<write,u8>, i: usize, v: u8) -> unit {
    if (i < len(s)) { store(element(s, i), v) } else { unit }
}
fn fill(s: span<write,u8>, v: u8) -> unit {
    loop (i = usize(0)) {
        if (i < len(s)) {
            store(element(s, i), v);
            continue(i + usize(1));
        } else { return unit; }
    }
}
fn work(a: HeapArray<u8>, b: HeapArray<u8>) -> HeapArray<u8> {
    let n = loan_read(a) { |r| len(array_span(r)) };
    loop (i = usize(0)) {
        if (i < n) {
            let p = loan_read(a) { |r| get(array_span(r), i) };
            let q = loan_read(b) { |r| get(array_span(r), i) };
            if (p > q) {
                release_heap(b);
                return a;
            } else {
                if (p < q) {
                    release_heap(a);
                    return b;
                } else { continue(i + usize(1)); }
            }
        } else {
            release_heap(b);
            return a;
        }
    }
}
export(c) fn run(nonnull s: span<read,u8>, x: u8) -> usize {
    match load(s) {
        None => { usize(4242) },
        Some(d) => {
            match try_heap_array<u8>(len(s)) {
                None => {
                    release_heap(d);
                    usize(4343)
                },
                Some(e) => {
                    loan_write(e) { |w| fill(array_span(w), x) };
                    finish(work(d, e))
                },
            }
        },
    }
}
