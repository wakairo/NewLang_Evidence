struct Range { start: usize, count: usize }

fn range_fits(r: Range, total: usize) -> bool {
    let start = r@start;
    let count = r@count;
    let room = total - start;
    count <= room
}
