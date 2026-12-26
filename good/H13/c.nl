sum Box { Empty, Full(HeapArray<u8>), }
export(c) fn go(k: u8) -> u8 {
    match try_heap_array<u8>(usize(4)) {
        None => { u8(255) },
        Some(b) => {
            loan_write(b) { |w|
                let s = array_span(w);
                store(element(s, usize(3)), k);
            };
            let o = Box::Full(b);
            let c = match o {
                Empty => { return u8(254); },
                Full(x) => { x },
            };
            let v = loan_read(c) { |r|
                let s = array_span(r);
                read(element(s, usize(3)))
            };
            release_heap(c);
            v
        },
    }
}
