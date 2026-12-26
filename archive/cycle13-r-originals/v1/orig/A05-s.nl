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
fn main() -> unit {
    let p = range_fits(Range { start: usize(0), count: usize(0) }, usize(0));
    assert(p);
    let q = range_fits(Range { start: usize(0), count: usize(1) }, usize(0));
    let q_n = if (q) { u8(1) } else { u8(0) };
    assert(q_n == u8(0));
    unit
}
