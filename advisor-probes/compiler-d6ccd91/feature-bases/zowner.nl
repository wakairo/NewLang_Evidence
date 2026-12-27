fn pick(c: bool, x: HeapArray<u8>, y: HeapArray<u8>) -> HeapArray<u8> { if (c) { release_heap(y); x } else { release_heap(x); y } }
fn first(t: span<read,u8>) -> i64 { if (usize(0) < len(t)) { i64(read(element(t, usize(0)))) } else { i64(0) } }
fn walk(h: HeapArray<u8>, i: span<read,u8>, k: usize) -> HeapArray<u8> {
    loop (j = usize(0)) {
        if (j >= len(i)) { break h; } else { unit };
        if (j == k) { break h; } else { unit };
        let c = read(element(i, j));
        loan_write(h) { |w| let t = array_span(w); if (j < len(t)) { store(element(t, j), c); unit } else { unit } };
        continue(j + usize(1));
    }
}
export(c) fn own_go(nonnull i: span<read,u8>, k: usize) -> i64 {
    match try_heap_array<u8>(usize(2)) {
        None => { i64(-1) },
        Some(x) => {
            match try_heap_array<u8>(usize(3)) {
                None => { release_heap(x); i64(-2) },
                Some(y) => {
                    let h = pick(k < usize(2), x, y);
                    let g = walk(h, i, k);
                    let v = loan_read(g) { |r| first(array_span(r)) };
                    release_heap(g);
                    v
                },
            }
        },
    }
}
