// The number of ways to put n queens on a board of n rows.
// columns holds the column of the queen in each row above.
fn safe(columns: span<read,usize>, row: usize, column: usize) -> bool {
    loop (r = usize(0)) {
        if (r >= row || r >= len(columns)) { return true; } else { unit };
        let c = read(element(columns, r));
        let across = if (c > column) { c - column } else { column - c };
        if (across == usize(0) || across == { row - r }) { return false; } else { unit };
        continue(r + usize(1));
    }
}
fn place(columns: span<write,usize>, row: usize) -> u64 {
    if (row >= len(columns)) { return u64(1); } else { unit };
    loop (c = usize(0), count = u64(0)) {
        if (c >= len(columns)) { return count; } else { unit };
        if (safe(columns, row, c)) {
            store(element(columns, row), c);
            let more = place(columns, row + usize(1));
            if (more > { u64(18446744073709551615) - count }) { return u64(18446744073709551615); } else { unit };
            continue(c + usize(1), count + more);
        } else { continue(c + usize(1), count); }
    }
}
// 0 also stands for a board that is too large, or no memory.
export(c) fn queens(n: usize) -> u64 {
    if (n > usize(16)) { return u64(0); } else { unit };
    match try_heap_array<usize>(n) {
        None => { u64(0) },
        Some(columns) => {
            let count = loan_write(columns) { |c| place(array_span(c), usize(0)) };
            release_heap(columns);
            count
        },
    }
}
