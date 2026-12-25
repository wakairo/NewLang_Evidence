fn insert(s: span<write,u8>, used: usize, x: u8) -> usize {
    if (used < len(s)) {
        let spot = loop (hole = used) {
            if (hole > usize(0)) {
                let k = hole - usize(1);
                let v = read(element(s, k));
                if (v > x) {
                    store(element(s, hole), v);
                    continue(k);
                } else { break hole; }
            } else { break hole; }
        };
        store(element(s, spot), x);
        used + usize(1)
    } else { used }
}

fn at(s: span<read,u8>, i: usize) -> u8 {
    if (i < len(s)) { read(element(s, i)) } else { u8(255) }
}

fn main() -> unit {
    let none = Array<u8,0>{};
    let one = Array<u8,1>{u8(0)};
    let many = Array<u8,4>{u8(2), u8(5), u8(9), u8(0)};
    let a = loan_write(none) { |r| insert(array_span(r), usize(0), u8(1)) };
    let b = loan_write(one) { |r| insert(array_span(r), usize(0), u8(6)) };
    let c = loan_write(many) { |r| insert(array_span(r), usize(3), u8(4)) };
    let d = loan_write(many) { |r| insert(array_span(r), usize(4), u8(1)) };
    let b0 = loan_read(one) { |r| at(array_span(r), usize(0)) };
    let c0 = loan_read(many) { |r| at(array_span(r), usize(0)) };
    let c1 = loan_read(many) { |r| at(array_span(r), usize(1)) };
    let c2 = loan_read(many) { |r| at(array_span(r), usize(2)) };
    let c3 = loan_read(many) { |r| at(array_span(r), usize(3)) };
    assert(a == usize(0));
    assert(b == usize(1));
    assert(c == usize(4));
    assert(d == usize(4));
    assert(b0 == u8(6));
    assert(c0 == u8(2));
    assert(c1 == u8(4));
    assert(c2 == u8(5));
    assert(c3 == u8(9));
    unit
}
