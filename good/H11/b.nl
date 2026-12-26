sum Any { Bytes(HeapArray<u8>), Words(HeapArray<u32>), Nothing, }
fn open_any(n: usize, wide: bool) -> Any {
    if (wide) {
        let w = match try_heap_array<u32>(n) {
            None => { return Any::Nothing; },
            Some(x) => { x },
        };
        return Any::Words(w);
    } else { };
    let b = match try_heap_array<u8>(n) {
        None => { return Any::Nothing; },
        Some(x) => { x },
    };
    Any::Bytes(b)
}
export(c) fn go(n: usize, wide: bool) -> usize {
    let idle = Any::Nothing;
    match idle {
        Nothing => { },
        Bytes(b) => { release_heap(b); },
        Words(w) => { release_heap(w); },
    };
    let a = open_any(n, wide);
    match a {
        Nothing => { usize(7777) },
        Bytes(b) => {
            let n1 = loan_read(b) { |r| len(array_span(r)) };
            release_heap(b);
            n1
        },
        Words(w) => {
            let n4 = loan_read(w) { |r| len(array_span(r)) };
            release_heap(w);
            if (n4 < usize(1000)) { n4 * usize(4) } else { usize(1) }
        },
    }
}
