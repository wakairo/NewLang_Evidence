fn reverse(s: span<write,u8>) -> unit {
    loop (lo = usize(0), hi = len(s)) {
        if (lo < hi) {
            let k = hi - usize(1);
            if (lo < k) {
                swap(element(s, lo), element(s, k));
                continue(lo + usize(1), k);
            } else { return unit; }
        } else { return unit; }
    }
}

fn at(s: span<read,u8>, i: usize) -> u8 {
    if (i < len(s)) { read(element(s, i)) } else { u8(255) }
}

fn main() -> unit {
    let none = Array<u8,0>{};
    let one = Array<u8,1>{u8(6)};
    let odd = Array<u8,3>{u8(1), u8(2), u8(3)};
    let even = Array<u8,4>{u8(1), u8(2), u8(3), u8(4)};
    loan_write(none) { |r| reverse(array_span(r)) };
    loan_write(one) { |r| reverse(array_span(r)) };
    loan_write(odd) { |r| reverse(array_span(r)) };
    loan_write(even) { |r| reverse(array_span(r)) };
    let a = loan_read(one) { |r| at(array_span(r), usize(0)) };
    let b = loan_read(odd) { |r| at(array_span(r), usize(0)) };
    let c = loan_read(odd) { |r| at(array_span(r), usize(1)) };
    let d = loan_read(odd) { |r| at(array_span(r), usize(2)) };
    let e = loan_read(even) { |r| at(array_span(r), usize(0)) };
    let f = loan_read(even) { |r| at(array_span(r), usize(1)) };
    let g = loan_read(even) { |r| at(array_span(r), usize(2)) };
    let h = loan_read(even) { |r| at(array_span(r), usize(3)) };
    assert(a == u8(6));
    assert(b == u8(3));
    assert(c == u8(2));
    assert(d == u8(1));
    assert(e == u8(4));
    assert(f == u8(3));
    assert(g == u8(2));
    assert(h == u8(1));
    unit
}
