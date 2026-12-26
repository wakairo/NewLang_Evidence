fn size_of(d: HeapArray<u8>) -> usize {
    let n = loan_read(d) { |r| len(array_span(r)) };
    release_heap(d);
    n
}
struct Two { left: HeapArray<u8>, right: HeapArray<u8> }
sum Swapped { Yes(Two), No(Two), }
fn flip(t: Two, go_on: bool) -> Swapped {
    if (go_on) {
        let Two { left: a, right: b } = t;
        Swapped::Yes(Two { left: b, right: a })
    } else { Swapped::No(t) }
}
fn score(t: Two) -> usize {
    let Two { left, right } = t;
    let a = size_of(left);
    let b = size_of(right);
    if (a < usize(100)) {
        if (b < usize(100)) {
            let k = a * usize(100);
            k + b
        } else { usize(1) }
    } else { usize(2) }
}
export(c) fn go(n: usize, m: usize, flag: bool) -> usize {
    match try_heap_array<u8>(n) {
        None => { usize(77777) },
        Some(a) => {
            match try_heap_array<u8>(m) {
                None => {
                    release_heap(a);
                    usize(88888)
                },
                Some(b) => {
                    match flip(Two { left: a, right: b }, flag) {
                        Yes(t) => { score(t) },
                        No(t) => { score(t) },
                    }
                },
            }
        },
    }
}
