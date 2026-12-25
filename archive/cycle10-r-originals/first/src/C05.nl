fn maxabs(x: span<read,i16>) -> i32 {
    loop (i = usize(0), hi = i16(0), lo = i16(0)) {
        if (i < len(x)) {
            let e = element(x, i);
            let v = read(e);
            let top = if (v > hi) { v } else { hi };
            let bottom = if (v < lo) { v } else { lo };
            continue(i + usize(1), top, bottom);
        } else {
            let up = i32(hi);
            let down = i32(0) - i32(lo);
            let best = if (up > down) { up } else { down };
            break best;
        }
    }
}
fn main() -> unit {
    let a = Array<i16,4>{i16(5), i16(-32768), i16(32767), i16(0)};
    let all = loan_read(a) { |r|
        let s = array_span(r);
        maxabs(s)
    };
    let one = loan_read(a) { |r|
        let s = array_span(r);
        let t = subspan(s, usize(2), usize(2));
        maxabs(t)
    };
    let none = loan_read(a) { |r|
        let s = array_span(r);
        let t = subspan(s, usize(4), usize(0));
        maxabs(t)
    };
    assert(all == i32(32768));
    assert(one == i32(32767));
    assert(none == i32(0));
    unit
}
