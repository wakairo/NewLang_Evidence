fn cell(m: ref<read,Array<i16,9>>, row: usize, column: usize) -> i64 {
    if (row >= usize(3)) { return i64(0); } else { };
    let line = subspan(array_span(m), row * usize(3), usize(3));
    if (column >= len(line)) { return i64(0); } else { };
    i64(read(element(line, column)))
}
fn product(x: i64, y: i64) -> i64 {
    assert(i64(-32768) <= x && x <= i64(32767));
    assert(i64(-32768) <= y && y <= i64(32767));
    x * y
}
fn dot(a: ref<read,Array<i16,9>>, b: ref<read,Array<i16,9>>, row: usize, column: usize) -> i64 {
    let p = product(cell(a, row, usize(0)), cell(b, usize(0), column));
    let q = product(cell(a, row, usize(1)), cell(b, usize(1), column));
    let r = product(cell(a, row, usize(2)), cell(b, usize(2), column));
    p + q + r
}
