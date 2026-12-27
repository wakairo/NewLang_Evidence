// The edit distance of two texts, with one row.
fn min3(a: usize, b: usize, c: usize) -> usize {
    let m = if (a < b) { a } else { b };
    if (m < c) { m } else { c }
}
fn distance(a: span<read,u8>, b: span<read,u8>, row: span<write,usize>) -> usize {
    if (len(row) <= len(b) || len(b) > usize(100000) || len(a) > usize(100000)) { return usize(0); } else { unit };
    loop (j = usize(0)) {
        if (j > len(b)) { break unit; } else { unit };
        store(element(row, j), j);
        continue(j + usize(1));
    };
    loop (i = usize(0)) {
        if (i >= len(a)) { break unit; } else { unit };
        let c = read(element(a, i));
        store(element(row, usize(0)), i + usize(1));
        loop (j = usize(0), diag = i, left = i + usize(1)) {
            if (j >= len(b)) { break unit; } else { unit };
            let up = read(element(row, j + usize(1)));
            let swap_cost = if (read(element(b, j)) == c) { usize(0) } else { usize(1) };
            if (up > usize(200000) || left > usize(200000) || diag > usize(200000)) { break unit; } else { unit };
            let v = min3(up + usize(1), left + usize(1), diag + swap_cost);
            store(element(row, j + usize(1)), v);
            continue(j + usize(1), up, v);
        };
        continue(i + usize(1));
    };
    read(element(row, len(b)))
}
export(c) fn edit_distance(nonnull a: span<read,u8>, nonnull b: span<read,u8>) -> i64 {
    if (len(a) > usize(100000) || len(b) > usize(100000)) { return i64(-1); } else { unit };
    match try_heap_array<usize>(len(b) + usize(1)) {
        None => { i64(-2) },
        Some(row) => {
            let d = loan_write(row) { |w| distance(a, b, array_span(w)) };
            release_heap(row);
            if (d > usize(200000)) { i64(-3) } else { i64(d) }
        },
    }
}
