struct Unrelated { flag: bool, width: u16 }

sum UnrelatedState { Idle, Busy(u8), }

fn unrelated_twice(x: u16) -> m16 {
    m16(x) + m16(x)
}

fn unrelated_level(s: UnrelatedState) -> u8 {
    match s {
        Idle => { u8(0) },
        Busy(n) => { n },
    }
}

fn unrelated_width(u: Unrelated) -> u16 {
    if (u@flag) { u@width } else { u16(0) }
}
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
    let w = Range { start: usize(3), count: usize(4) };
    let p = range_fits(w, usize(7));
    assert(p);
    let q = range_fits(w, usize(6));
    let q_n = if (q) { u8(1) } else { u8(0) };
    assert(q_n == u8(0));
    let z = range_fits(w, usize(2));
    let z_n = if (z) { u8(1) } else { u8(0) };
    assert(z_n == u8(0));
    unit
}
