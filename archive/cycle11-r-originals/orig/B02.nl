fn peak(s: span<read,u8>) -> u8 {
    if (usize(0) < len(s)) {
        let at = loop (i = usize(1), best = usize(0)) {
            if (i < len(s)) {
                if (read(element(s, i)) > read(element(s, best))) {
                    continue(i + usize(1), i);
                } else {
                    continue(i + usize(1), best);
                }
            } else { break best; }
        };
        read(element(s, at))
    } else { u8(0) }
}

fn main() -> unit {
    let none = Array<u8,0>{};
    let one = Array<u8,1>{u8(9)};
    let many = Array<u8,5>{u8(3), u8(8), u8(2), u8(8), u8(5)};
    let a = loan_read(none) { |r| peak(array_span(r)) };
    let b = loan_read(one) { |r| peak(array_span(r)) };
    let c = loan_read(many) { |r| peak(array_span(r)) };
    assert(a == u8(0));
    assert(b == u8(9));
    assert(c == u8(8));
    unit
}
