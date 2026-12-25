fn mirrored(s: span<read,u8>) -> bool {
    loop (lo = usize(0), hi = len(s)) {
        if (lo < hi) {
            let last = hi - usize(1);
            if (read(element(s, lo)) != read(element(s, last))) { return false; } else { };
            continue(lo + usize(1), last);
        } else { return true; }
    }
}

fn main() -> unit {
    let none = Array<u8,0>{};
    let one = Array<u8,1>{u8(4)};
    let odd = Array<u8,5>{u8(1), u8(2), u8(3), u8(2), u8(1)};
    let even = Array<u8,4>{u8(1), u8(2), u8(2), u8(1)};
    let off = Array<u8,4>{u8(1), u8(2), u8(3), u8(1)};
    let a = loan_read(none) { |r| let s = array_span(r); mirrored(s) };
    let b = loan_read(one) { |r| let s = array_span(r); mirrored(s) };
    let c = loan_read(odd) { |r| let s = array_span(r); mirrored(s) };
    let d = loan_read(even) { |r| let s = array_span(r); mirrored(s) };
    let e = loan_read(off) { |r| let s = array_span(r); mirrored(s) };
    let differs = if (e) { false } else { true };
    assert(a);
    assert(b);
    assert(c);
    assert(d);
    assert(differs);
    unit
}
