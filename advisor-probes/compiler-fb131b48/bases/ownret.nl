fn trim(h: HeapArray<u8>, n: usize) -> Option<HeapArray<u8>> {
    loop (i = usize(0)) {
        let room = loan_read(h) { |r| len(array_span(r)) };
        if (i >= room) { release_heap(h); return Option<HeapArray<u8>>::None; } else { unit };
        if (i >= n) { return Option<HeapArray<u8>>::Some(h); } else { unit };
        loan_write(h) { |w| let s = array_span(w); if (i < len(s)) { store(element(s, i), u8(3)); } else { unit } };
        continue(i + usize(1));
    }
}
export(c) fn go(n: usize, k: usize) -> usize {
    match try_heap_array<u8>(n % usize(40)) {
        None => { usize(0) },
        Some(h) => { match trim(h, k) {
            None => { usize(1) },
            Some(g) => {
                let r = loan_read(g) { |q| let s = array_span(q); if (k < len(s)) { usize(read(element(s, k))) } else { usize(2) } };
                release_heap(g);
                r
            },
        } },
    }
}
