fn squeeze(s: span<write,u8>, x: u8) -> usize {
    loop (i = usize(0), kept = usize(0)) {
        if (i < len(s)) {
            let v = read(element(s, i));
            if (v == x) {
                continue(i + usize(1), kept);
            } else {
                store(element(s, kept), v);
                continue(i + usize(1), kept + usize(1));
            }
        } else { break kept; }
    }
}

fn at(s: span<read,u8>, i: usize) -> u8 {
    if (i < len(s)) { read(element(s, i)) } else { u8(255) }
}

fn main() -> unit {
    let none = Array<u8,0>{};
    let one = Array<u8,1>{u8(5)};
    let many = Array<u8,5>{u8(5), u8(1), u8(5), u8(2), u8(3)};
    let a = loan_write(none) { |r| squeeze(array_span(r), u8(5)) };
    let b = loan_write(one) { |r| squeeze(array_span(r), u8(5)) };
    let c = loan_write(many) { |r| squeeze(array_span(r), u8(5)) };
    let v0 = loan_read(many) { |r| at(array_span(r), usize(0)) };
    let v1 = loan_read(many) { |r| at(array_span(r), usize(1)) };
    let v2 = loan_read(many) { |r| at(array_span(r), usize(2)) };
    let v3 = loan_read(many) { |r| at(array_span(r), usize(3)) };
    assert(a == usize(0));
    assert(b == usize(0));
    assert(c == usize(3));
    assert(v0 == u8(1));
    assert(v1 == u8(2));
    assert(v2 == u8(3));
    assert(v3 == u8(2));
    unit
}
