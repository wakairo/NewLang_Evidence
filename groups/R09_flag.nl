fn add_cap(a: usize, b: usize) -> usize {
    if (a <= usize(1000000)) {
        if (b <= usize(1000000)) { a + b } else { usize(999999999) }
    } else { usize(999999999) }
}
fn put(s: span<write,u8>, i: usize, v: u8) -> unit {
    if (i < len(s)) { store(element(s, i), v) } else { unit }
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
fn work(s: span<read,u8>, x: u8) -> Option<HeapArray<u8>> {
    match try_heap_array<u8>(len(s)) {
        None => { Option<HeapArray<u8>>::None },
        Some(d) => {
            let clean = loop (i = usize(0)) {
                if (i < len(s)) {
                    let v = read(element(s, i));
                    if (v == x) { break false; } else {
                        loan_write(d) { |w| put(array_span(w), i, v) };
                        continue(i + usize(1));
                    }
                } else { break true; }
            };
            if (clean) { Option<HeapArray<u8>>::Some(d) } else {
                release_heap(d);
                Option<HeapArray<u8>>::None
            }
        },
    }
}
export(c) fn run(nonnull s: span<read,u8>, x: u8) -> usize {
    match work(s, x) {
        None => { usize(7777) },
        Some(d) => { add_cap(usize(10000), finish(d)) },
    }
}
