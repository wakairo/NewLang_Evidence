fn last_at(s: span<read,u8>, x: u8) -> usize {
    loop (n = len(s)) {
        if (n > usize(0)) {
            let k = n - usize(1);
            if (read(element(s, k)) == x) { return k; } else { continue(k); }
        } else { return len(s); }
    }
}

fn main() -> unit {
    let none = Array<u8,0>{};
    let one = Array<u8,1>{u8(7)};
    let many = Array<u8,4>{u8(1), u8(2), u8(1), u8(3)};
    let a = loan_read(none) { |r| last_at(array_span(r), u8(7)) };
    let b = loan_read(one) { |r| last_at(array_span(r), u8(7)) };
    let c = loan_read(one) { |r| last_at(array_span(r), u8(8)) };
    let d = loan_read(many) { |r| last_at(array_span(r), u8(1)) };
    let e = loan_read(many) { |r| last_at(array_span(r), u8(9)) };
    assert(a == usize(0));
    assert(b == usize(0));
    assert(c == usize(1));
    assert(d == usize(2));
    assert(e == usize(4));
    unit
}
