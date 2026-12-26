struct Got { data: HeapArray<u8>, tries: usize }
fn acquire(want: usize) -> Option<Got> {
    loop (n = want, tries = usize(1)) {
        match try_heap_array<u8>(n) {
            Some(d) => { return Option<Got>::Some(Got { data: d, tries: tries }); },
            None => {
                if (tries < usize(4)) { continue(n / usize(2), tries + usize(1)); } else { return Option<Got>::None; }
            },
        }
    }
}
fn add_cap(a: usize, b: usize) -> usize {
    if (a <= usize(1000000)) {
        if (b <= usize(1000000)) { a + b } else { usize(999999999) }
    } else { usize(999999999) }
}
export(c) fn run(nonnull s: span<read,u8>, x: u8) -> usize {
    match acquire(usize(x)) {
        None => { usize(4242) },
        Some(g) => {
            let Got { data, tries } = g;
            let n = loan_read(data) { |r| len(array_span(r)) };
            release_heap(data);
            if (tries <= usize(4)) { add_cap(tries * usize(1000), n) } else { usize(1) }
        },
    }
}
