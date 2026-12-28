fn is_safe(columns: span<read,usize>, row: usize, column: usize) -> bool {
    let rows = if (row < len(columns)) { row } else { len(columns) };
    loop (left = rows) {
        if (left == usize(0)) { return true; } else { };
        let above = left - usize(1);
        assert(above < len(columns) && above < row);
        let taken = read(element(columns, above));
        let gap = row - above;
        if (taken == column) { return false; } else { };
        if (taken > column && taken - column == gap) { return false; } else { };
        if (taken < column && column - taken == gap) { return false; } else { };
        continue(above);
    }
}
fn count_from(columns: span<write,usize>, row: usize) -> Option<u32> {
    let size = len(columns);
    if (row >= size) { return Option<u32>::Some(u32(1)); } else { };
    loop (left = size, found = u32(0)) {
        if (left == usize(0)) { return Option<u32>::Some(found); } else { };
        let column = left - usize(1);
        if (!is_safe(columns, row, column)) { continue(column, found); } else { };
        store(element(columns, row), column);
        let more = match count_from(columns, row + usize(1)) { None => { return Option<u32>::None; }, Some(x) => { x }, };
        if (found > u32(4294967295) - more) { return Option<u32>::None; } else { };
        continue(column, found + more);
    }
}
