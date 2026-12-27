fn same(small: bool, n: usize, m: usize, k: usize, x: u8) -> u8 {
    if (k >= n) { return u8(0); } else { unit };
    let d = match try_heap_array<u8>(n) { Some(v) => { v }, None => { return u8(0); } };
    let e = match try_heap_array<u8>(m) { Some(v) => { v }, None => { release_heap(d); return u8(0); } };
    let keep = if (small) { release_heap(e); d } else { release_heap(d); e };
    loan_write(keep) { |w| store(element(array_span(w), k), x) };
    release_heap(keep);
    x
}
