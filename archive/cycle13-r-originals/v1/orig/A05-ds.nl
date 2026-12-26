struct Range { start: usize, count: usize }

fn range_fits(r: Range, total: usize) -> bool {
    let start = r@start;
    let count = r@count;
    if (start <= total) {
        let room = total - start;
        count <= room
    } else {
        false
    }
}
fn relay_call(r: Range, total: usize) -> bool {
    range_fits(r, total)
}
