fn add_cap(a: usize, b: usize) -> usize {
    if (a <= usize(1000000)) {
        if (b <= usize(1000000)) { a + b } else { usize(999999999) }
    } else { usize(999999999) }
}
fn put32(s: span<write,u32>, i: usize, v: u32) -> unit {
    if (i < len(s)) { store(element(s, i), v) } else { unit }
}
fn total32(s: span<read,u32>) -> usize {
    loop (i = usize(0), acc = usize(0)) {
        if (i < len(s)) {
            let v = usize(read(element(s, i)));
            continue(i + usize(1), add_cap(acc, v));
        } else { return acc; }
    }
}
fn work(d: HeapArray<u32>, s: span<read,u8>) -> HeapArray<u32> {
    let stopped = loop (i = usize(0), sum = u32(0), stop = false) {
        if (stop) { break true; } else {
            if (i < len(s)) {
                if (sum > u32(500)) { continue(i, sum, true); } else {
                    let next = sum + u32(read(element(s, i)));
                    loan_write(d) { |w| put32(array_span(w), i, next) };
                    continue(i + usize(1), next, false);
                }
            } else { break false; }
        }
    };
    if (stopped) { d } else { d }
}
export(c) fn run(nonnull s: span<read,u8>, x: u8) -> usize {
    match try_heap_array<u32>(len(s)) {
        None => { usize(4242) },
        Some(d) => {
            let e = work(d, s);
            let t = loan_read(e) { |r| total32(array_span(r)) };
            release_heap(e);
            t
        },
    }
}
