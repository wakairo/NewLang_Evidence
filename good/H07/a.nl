struct Pair { a: HeapArray<u8>, b: HeapArray<u16> }
fn weigh(p: Pair) -> usize {
    let Pair { a, b } = p;
    let x = loan_read(a) { |r| len(array_span(r)) };
    let y = loan_read(b) { |r| len(array_span(r)) };
    release_heap(b);
    release_heap(a);
    if (x < usize(1000)) {
        if (y < usize(1000)) {
            let k = x * usize(1000);
            k + y
        } else { usize(1) }
    } else { usize(2) }
}
fn make(n: usize, m: usize) -> Option<Pair> {
    match try_heap_array<u8>(n) {
        None => { Option<Pair>::None },
        Some(a) => {
            match try_heap_array<u16>(m) {
                None => {
                    release_heap(a);
                    Option<Pair>::None
                },
                Some(b) => { Option<Pair>::Some(Pair { a: a, b: b }) },
            }
        },
    }
}
export(c) fn go(n: usize, m: usize) -> usize {
    match make(n, m) {
        None => { usize(7777777) },
        Some(p) => { weigh(p) },
    }
}
