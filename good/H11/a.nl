sum Any { Bytes(HeapArray<u8>), Words(HeapArray<u32>), Nothing, }
fn open_any(n: usize, wide: bool) -> Any {
    if (wide) {
        match try_heap_array<u32>(n) {
            None => { Any::Nothing },
            Some(w) => { Any::Words(w) },
        }
    } else {
        match try_heap_array<u8>(n) {
            None => { Any::Nothing },
            Some(b) => { Any::Bytes(b) },
        }
    }
}
fn close_any(a: Any) -> usize {
    match a {
        Bytes(b) => {
            let n = loan_read(b) { |r| len(array_span(r)) };
            release_heap(b);
            n
        },
        Words(w) => {
            let n = loan_read(w) { |r| len(array_span(r)) };
            release_heap(w);
            if (n < usize(1000)) { n * usize(4) } else { usize(1) }
        },
        Nothing => { usize(7777) },
    }
}
export(c) fn go(n: usize, wide: bool) -> usize {
    let idle = Any::Nothing;
    let z = close_any(idle);
    if (z == usize(7777)) { close_any(open_any(n, wide)) } else { usize(3) }
}
