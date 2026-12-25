fn rfind(s: span<read,u8>, x: u8) -> usize {
    loop (i = len(s)) {
        if (i == usize(0)) { return len(s); } else { };
        let at = i - usize(1);
        if (read(element(s, at)) == x) { return at; } else { continue(at); }
    }
}

fn main() -> unit {
    let none = Array<u8,0>{};
    let one = Array<u8,1>{u8(7)};
    let many = Array<u8,6>{u8(3), u8(7), u8(1), u8(7), u8(2), u8(9)};
    let a = loan_read(none) { |r| let s = array_span(r); rfind(s, u8(7)) };
    let b = loan_read(one) { |r| let s = array_span(r); rfind(s, u8(7)) };
    let c = loan_read(one) { |r| let s = array_span(r); rfind(s, u8(8)) };
    let d = loan_read(many) { |r| let s = array_span(r); rfind(s, u8(7)) };
    let e = loan_read(many) { |r| let s = array_span(r); rfind(s, u8(3)) };
    let f = loan_read(many) { |r| let s = array_span(r); rfind(s, u8(5)) };
    assert(a == usize(0));
    assert(b == usize(0));
    assert(c == usize(1));
    assert(d == usize(3));
    assert(e == usize(0));
    assert(f == usize(6));
    unit
}
