fn same(a: span<read,u8>, b: span<read,u8>) -> bool {
    if (len(a) != len(b)) { return false; } else { };
    loop (i = usize(0)) {
        if (i < len(a)) {
            if (i < len(b)) {
                if (read(element(a, i)) != read(element(b, i))) { return false; } else { };
                continue(i + usize(1));
            } else { return false; }
        } else { return true; }
    }
}

fn main() -> unit {
    let none = Array<u8,0>{};
    let one = Array<u8,1>{u8(1)};
    let two = Array<u8,2>{u8(1), u8(2)};
    let odd = Array<u8,2>{u8(1), u8(3)};
    let a = loan_read(none) { |p| loan_read(none) { |q| same(array_span(p), array_span(q)) } };
    let b = loan_read(one) { |p| loan_read(two) { |q| same(array_span(p), array_span(q)) } };
    let c = loan_read(two) { |p| loan_read(two) { |q| same(array_span(p), array_span(q)) } };
    let d = loan_read(two) { |p| loan_read(odd) { |q| same(array_span(p), array_span(q)) } };
    let e = loan_read(one) { |p| loan_read(none) { |q| same(array_span(p), array_span(q)) } };
    assert(a);
    let b_bit = if (b) { u8(1) } else { u8(0) };
    assert(b_bit == u8(0));
    assert(c);
    let d_bit = if (d) { u8(1) } else { u8(0) };
    assert(d_bit == u8(0));
    let e_bit = if (e) { u8(1) } else { u8(0) };
    assert(e_bit == u8(0));
    unit
}
