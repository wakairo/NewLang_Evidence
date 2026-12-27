fn grow(old: HeapArray<u8>, n: usize) -> HeapArray<u8> {
    match try_heap_array<u8>(n) {
        None => { old },
        Some(v) => { release_heap(old); v },
    }
}
fn same(small: bool, n: usize, k: usize, x: u8) -> u8 {
    if (k >= n) { return u8(0); } else { unit };
    let d = match try_heap_array<u8>(n) { Some(v) => { v }, None => { return u8(0); } };
    let e = match try_heap_array<u8>(n) { Some(v) => { v }, None => { release_heap(d); return u8(0); } };
    let keep = if (small) { release_heap(e); d } else { release_heap(d); e };
    loan_write(keep) { |w| store(element(array_span(w), k), x) };
    let v = loan_read(keep) { |r| read(element(array_span(r), k)) };
    release_heap(keep);
    v
}
fn main() -> unit {
    let x = same(true, usize(5), usize(4), u8(3));
    let y = same(false, usize(5), usize(4), u8(3));
    assert(x == u8(3));
    assert(y == u8(3));
    match try_heap_array<u8>(usize(2)) { None => { unit }, Some(v) => { let g = grow(v, usize(6)); release_heap(g); unit } }
}
