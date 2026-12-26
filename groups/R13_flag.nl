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
fn work(d: HeapArray<u8>, x: u8) -> HeapArray<u8> {
    let n = loan_read(d) { |r| len(array_span(r)) };
    let hit = loop (i = usize(0)) {
        if (i < n) {
            let v = loan_read(d) { |r| get(array_span(r), i) };
            if (v == x) { break true; } else {
                loan_write(d) { |w| put(array_span(w), i, u8(0)) };
                continue(i + usize(1));
            }
        } else { break false; }
    };
    if (hit) { d } else { d }
}
export(c) fn run(nonnull s: span<read,u8>, x: u8) -> usize {
    match load(s) {
        None => { usize(4242) },
        Some(d) => {
            finish(work(d, x))
        },
    }
}
