fn add_cap(a: usize, b: usize) -> usize {
    if (a <= usize(1000000)) {
        if (b <= usize(1000000)) { a + b } else { usize(999999999) }
    } else { usize(999999999) }
}
fn seal(d: span<write,byte>, s: span<read,u8>, x: u8) -> usize {
    loop (i = usize(0)) {
        if (i < len(d) && i < len(s)) {
            let v = read(element(s, i));
            if (v < x) { store(element(d, i), byte(v)) } else { store(element(d, i), byte(x)) };
            continue(i + usize(1));
        } else { return i; }
    }
}
fn weigh(d: span<read,byte>) -> usize {
    loop (i = usize(0), acc = usize(0)) {
        if (i < len(d)) {
            let b = read(element(d, i));
            continue(i + usize(1), add_cap(acc, usize(u8(b))));
        } else { return acc; }
    }
}
export(c) fn run(nonnull s: span<read,u8>, x: u8) -> usize {
    match try_heap_array<byte>(usize(5)) {
        None => { usize(4242) },
        Some(d) => {
            let n = loan_write(d) { |w| seal(array_span(w), s, x) };
            let t = loan_read(d) { |r| weigh(array_span(r)) };
            release_heap(d);
            if (n <= usize(5)) { add_cap(n * usize(10000), t) } else { usize(0) }
        },
    }
}
