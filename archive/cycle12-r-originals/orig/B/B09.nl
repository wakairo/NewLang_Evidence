fn drop_zeros(s: span<write,i16>) -> usize {
    loop (from = usize(0), to = usize(0)) {
        if (from < len(s)) {
            let v = read(element(s, from));
            if (v == i16(0)) { continue(from + usize(1), to); } else { };
            store(element(s, to), v);
            continue(from + usize(1), to + usize(1));
        } else { return to; }
    }
}

fn main() -> unit {
    let none = Array<i16,0>{};
    let zero = Array<i16,1>{i16(0)};
    let one = Array<i16,1>{i16(-4)};
    let many = Array<i16,6>{i16(0), i16(8), i16(0), i16(-2), i16(0), i16(6)};
    let a = loan_write(none) { |w| let s = array_span(w); drop_zeros(s) };
    let b = loan_write(zero) { |w| let s = array_span(w); drop_zeros(s) };
    let c = loan_write(one) { |w| let s = array_span(w); drop_zeros(s) };
    let d = loan_write(many) { |w| let s = array_span(w); drop_zeros(s) };
    let one0 = loan_read(one) { |r| let s = array_span(r); read(element(s, usize(0))) };
    let m0 = loan_read(many) { |r| let s = array_span(r); read(element(s, usize(0))) };
    let m1 = loan_read(many) { |r| let s = array_span(r); read(element(s, usize(1))) };
    let m2 = loan_read(many) { |r| let s = array_span(r); read(element(s, usize(2))) };
    let m3 = loan_read(many) { |r| let s = array_span(r); read(element(s, usize(3))) };
    let m5 = loan_read(many) { |r| let s = array_span(r); read(element(s, usize(5))) };
    assert(a == usize(0));
    assert(b == usize(0));
    assert(c == usize(1));
    assert(d == usize(3));
    assert(one0 == i16(-4));
    assert(m0 == i16(8));
    assert(m1 == i16(-2));
    assert(m2 == i16(6));
    assert(m3 == i16(-2));
    assert(m5 == i16(6));
    unit
}
