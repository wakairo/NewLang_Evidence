fn size_of(d: HeapArray<u8>) -> usize {
    let n = loan_read(d) { |r| len(array_span(r)) };
    release_heap(d);
    n
}
struct Two { left: HeapArray<u8>, right: HeapArray<u8> }
sum Swapped { Yes(Two), No(Two), }
fn flip(t: Two, go_on: bool) -> Swapped {
    if (go_on) { } else { return Swapped::No(t); };
    let Two { right, left } = t;
    let u = Two { right: left, left: right };
    return Swapped::Yes(u);
}
export(c) fn go(n: usize, m: usize, flag: bool) -> usize {
    let a = match try_heap_array<u8>(n) {
        None => { return usize(77777); },
        Some(x) => { x },
    };
    let b = match try_heap_array<u8>(m) {
        None => {
            release_heap(a);
            return usize(88888);
        },
        Some(x) => { x },
    };
    let s = flip(Two { left: a, right: b }, flag);
    let t = match s {
        Yes(u) => { u },
        No(u) => { u },
    };
    let Two { left, right } = t;
    let p = size_of(left);
    let q = size_of(right);
    if (p < usize(100)) {
        if (q < usize(100)) {
            let k = p * usize(100);
            k + q
        } else { usize(1) }
    } else { usize(2) }
}
