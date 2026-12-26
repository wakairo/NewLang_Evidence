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
fn main() -> unit {
    let w = Range { start: usize(3), count: usize(4) };
    let p = relay_call(w, usize(7));
    assert(p);
    let q = relay_call(w, usize(6));
    let q_n = if (q) { u8(1) } else { u8(0) };
    assert(q_n == u8(0));
    let z = relay_call(w, usize(2));
    let z_n = if (z) { u8(1) } else { u8(0) };
    assert(z_n == u8(0));
    unit
}
