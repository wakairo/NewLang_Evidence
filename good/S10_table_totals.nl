struct Table { cells: HeapArray<i64>, rows: usize, cols: usize }

fn new_table(rows: usize, cols: usize) -> Option<Table> {
    if (cols == usize(0) || rows <= usize(1000000) / cols) {
        match try_heap_array<i64>(rows * cols) {
            None => { Option<Table>::None },
            Some(cells) => { Option<Table>::Some(Table { cells: cells, rows: rows, cols: cols }) },
        }
    } else { Option<Table>::None }
}

fn position(t: ref<read,Table>, row: usize, col: usize) -> Option<usize> {
    let rows = read(t@rows);
    let cols = read(t@cols);
    if (row < rows && col < cols && rows <= usize(1000000) && cols <= usize(1000000)) {
        Option<usize>::Some(row * cols + col)
    } else { Option<usize>::None }
}

fn put(t: ref<write,Table>, row: usize, col: usize, value: i64) -> bool {
    match position(t, row, col) {
        None => { false },
        Some(at) => {
            let cells = array_span(t@cells);
            if (at < len(cells)) { store(element(cells, at), value); true } else { false }
        },
    }
}

fn get(t: ref<read,Table>, row: usize, col: usize) -> i64 {
    match position(t, row, col) {
        None => { i64(0) },
        Some(at) => {
            let cells = array_span(t@cells);
            if (at < len(cells)) { read(element(cells, at)) } else { i64(0) }
        },
    }
}

fn clamp_add(a: i64, b: i64) -> i64 {
    let limit = i64(1000000000000);
    if (a >= i64(-1000000000000) && a <= limit && b >= i64(-1000000000000) && b <= limit) { a + b } else { limit }
}

fn row_total(t: ref<read,Table>, row: usize) -> i64 {
    loop (c = usize(0), sum = i64(0)) {
        if (c < read(t@cols)) { continue(c + usize(1), clamp_add(sum, get(t, row, c))); } else { break sum; }
    }
}

fn col_total(t: ref<read,Table>, col: usize) -> i64 {
    loop (r = usize(0), sum = i64(0)) {
        if (r < read(t@rows)) { continue(r + usize(1), clamp_add(sum, get(t, r, col))); } else { break sum; }
    }
}

fn fill_row(t: ref<write,Table>, row: usize) -> unit {
    loop (c = usize(0)) {
        if (c < read(t@cols) && c < usize(1000) && row < usize(1000)) {
            let ok = put(t, row, c, i64(row) * i64(10) + i64(c));
            continue(c + usize(1));
        } else { break unit; }
    }
}

fn end_table(t: Table) -> unit {
    let Table { cells, rows, cols } = t;
    release_heap(cells)
}

fn main() -> unit {
    match new_table(usize(3), usize(4)) {
        None => { assert(false); },
        Some(t) => {
            loan_write(t) { |w|
                fill_row(w, usize(0));
                fill_row(w, usize(1));
                fill_row(w, usize(2));
            };
            let last_row = loan_read(t) { |r| row_total(r, usize(2)) };
            assert(last_row == i64(86));
            let last_col = loan_read(t) { |r| col_total(r, usize(3)) };
            assert(last_col == i64(39));
            let outside = loan_write(t) { |w| put(w, usize(3), usize(0), i64(1)) };
            assert(!outside);
            end_table(t);
        },
    };
    let refused = match new_table(usize(1000000), usize(1000000)) {
        None => { true },
        Some(t) => { end_table(t); false },
    };
    assert(refused);
}
