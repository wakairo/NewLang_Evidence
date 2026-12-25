fn key_length(s: span<read,u8>) -> usize {
    let colon = loop (i = usize(0)) {
        if (i < len(s)) {
            if (read(element(s, i)) == u8(58)) { break i; } else { continue(i + usize(1)); }
        } else { break len(s); }
    };
    loop (end = colon) {
        if (end > usize(0)) {
            let last = end - usize(1);
            if (read(element(s, last)) == u8(32)) { continue(last); } else { return end; }
        } else { return usize(0); }
    }
}

fn main() -> unit {
    let none = Array<u8,0>{};
    let one = Array<u8,1>{u8(58)};
    let many = Array<u8,7>{u8(107), u8(101), u8(121), u8(32), u8(32), u8(58), u8(49)};
    let bare = Array<u8,3>{u8(107), u8(118), u8(32)};
    let a = loan_read(none) { |r| let s = array_span(r); key_length(s) };
    let b = loan_read(one) { |r| let s = array_span(r); key_length(s) };
    let c = loan_read(many) { |r| let s = array_span(r); key_length(s) };
    let d = loan_read(bare) { |r| let s = array_span(r); key_length(s) };
    assert(a == usize(0));
    assert(b == usize(0));
    assert(c == usize(3));
    assert(d == usize(2));
    unit
}
