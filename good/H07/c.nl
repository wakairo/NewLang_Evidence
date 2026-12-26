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
sum Made { Neither, Both(Pair), }
fn add(a: HeapArray<u8>, m: usize) -> Made {
    match try_heap_array<u16>(m) {
        Some(b) => { return Made::Both(Pair { b: b, a: a }); },
        None => { release_heap(a); },
    };
    Made::Neither
}
fn make(n: usize, m: usize) -> Made {
    match try_heap_array<u8>(n) {
        None => { Made::Neither },
        Some(a) => { add(a, m) },
    }
}
export(c) fn go(n: usize, m: usize) -> usize {
    match make(n, m) {
        Neither => { usize(7777777) },
        Both(p) => { weigh(p) },
    }
}
