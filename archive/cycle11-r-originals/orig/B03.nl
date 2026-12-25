fn after(s: span<read,u8>, x: u8, missing: u8) -> u8 {
    let at = loop (i = usize(0)) {
        if (i < len(s)) {
            if (read(element(s, i)) == x) { break i + usize(1); } else { continue(i + usize(1)); }
        } else { break i; }
    };
    if (at < len(s)) { read(element(s, at)) } else { missing }
}

fn main() -> unit {
    let none = Array<u8,0>{};
    let one = Array<u8,1>{u8(4)};
    let many = Array<u8,4>{u8(6), u8(4), u8(5), u8(4)};
    let a = loan_read(none) { |r| after(array_span(r), u8(4), u8(99)) };
    let b = loan_read(one) { |r| after(array_span(r), u8(4), u8(99)) };
    let c = loan_read(many) { |r| after(array_span(r), u8(4), u8(99)) };
    let d = loan_read(many) { |r| after(array_span(r), u8(6), u8(99)) };
    let e = loan_read(many) { |r| after(array_span(r), u8(1), u8(99)) };
    assert(a == u8(99));
    assert(b == u8(99));
    assert(c == u8(5));
    assert(d == u8(4));
    assert(e == u8(99));
    unit
}
