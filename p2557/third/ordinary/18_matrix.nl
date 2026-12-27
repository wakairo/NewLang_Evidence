struct Matrix { cells: HeapArray<i64>, rows: usize, cols: usize }
fn create(rows: usize, cols: usize) -> Option<Matrix> {
    if (rows > usize(1000) || cols > usize(1000)) { return Option<Matrix>::None; } else { unit };
    match try_heap_array<i64>(rows * cols) {
        None => { Option<Matrix>::None },
        Some(h) => { Option<Matrix>::Some(Matrix { cells: h, rows: rows, cols: cols }) },
    }
}
fn get(m: ref<read,Matrix>, r: usize, c: usize) -> i64 {
    let s = array_span(m@cells);
    let rows = read(m@rows);
    let cols = read(m@cols);
    if (r >= rows || c >= cols || rows > usize(1000) || cols > usize(1000)) { return i64(0); } else { unit };
    if (len(s) < { rows * cols }) { return i64(0); } else { unit };
    read(element(s, { r * cols } + c))
}
fn set(m: ref<write,Matrix>, r: usize, c: usize, v: i64) -> bool {
    let s = array_span(m@cells);
    let rows = read(m@rows);
    let cols = read(m@cols);
    if (r >= rows || c >= cols || rows > usize(1000) || cols > usize(1000)) { return false; } else { unit };
    let at = { r * cols } + c;
    if (at >= len(s)) { return false; } else { unit };
    store(element(s, at), v);
    true
}
fn dot(a: ref<read,Matrix>, b: ref<read,Matrix>, r: usize, c: usize) -> i64 {
    let n = read(a@cols);
    loop (k = usize(0), sum = i64(0)) {
        if (k >= n) { return sum; } else { unit };
        let x = get(a, r, k);
        let y = get(b, k, c);
        let top = i64(1000000);
        let low = i64(-1000000);
        if (x > top || x < low || y > top || y < low) { return sum; } else { unit };
        if (sum > i64(1000000000000000) || sum < i64(-1000000000000000)) { return sum; } else { unit };
        continue(k + usize(1), sum + { x * y });
    }
}
fn fill(a: ref<read,Matrix>, b: ref<read,Matrix>, out: ref<write,Matrix>) -> unit {
    let rows = read(out@rows);
    let cols = read(out@cols);
    loop (r = usize(0), c = usize(0)) {
        if (r >= rows) { return unit; } else { unit };
        if (c >= cols) { continue(r + usize(1), usize(0)); } else { unit };
        set(out, r, c, dot(a, b, r, c));
        continue(r, c + usize(1));
    }
}
fn multiply(a: ref<read,Matrix>, b: ref<read,Matrix>) -> Option<Matrix> {
    if (read(a@cols) != read(b@rows)) { return Option<Matrix>::None; } else { unit };
    match create(read(a@rows), read(b@cols)) {
        None => { Option<Matrix>::None },
        Some(m) => {
            loan_write(m) { |w| fill(a, b, w) };
            Option<Matrix>::Some(m)
        },
    }
}
fn drop(m: Matrix) -> unit { let Matrix { cells, rows, cols } = m; release_heap(cells) }
fn main() -> unit {
    match create(usize(2), usize(2)) {
        None => { unit },
        Some(a) => {
            loan_write(a) { |w| set(w, usize(0), usize(0), i64(1)); set(w, usize(0), usize(1), i64(2)); set(w, usize(1), usize(0), i64(3)); set(w, usize(1), usize(1), i64(4)) };
            let sq = loan_read(a) { |r| multiply(r, r) };
            drop(a);
            match sq {
                None => { unit },
                Some(m) => {
                    let v = loan_read(m) { |r| get(r, usize(1), usize(1)) };
                    drop(m);
                    assert(v == i64(22));
                },
            }
        },
    }
}
