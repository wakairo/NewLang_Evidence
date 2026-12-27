fn work(small: bool, x: u8) -> u8 {
    let d = match try_heap_array<u8>(usize(8)) { Some(v) => { v }, None => { return u8(0); } };
    let e = match try_heap_array<u8>(usize(3)) { Some(v) => { v }, None => { release_heap(d); return u8(0); } };
    let keep = if (small) { release_heap(e); d } else { release_heap(d); e };
    loan_write(keep) { |w| store(element(array_span(w), usize(3)), x) };
    release_heap(keep);
    x
}
