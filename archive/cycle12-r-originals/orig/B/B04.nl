fn reverse_if(s: span<write,u16>, wanted: bool) -> usize {
    if (wanted) {
        loop (lo = usize(0), hi = len(s)) {
            if (lo < hi) {
                let last = hi - usize(1);
                if (lo < last) {
                    swap(element(s, lo), element(s, last));
                    continue(lo + usize(1), last);
                } else { break lo; }
            } else { break lo; }
        }
    } else { len(s) }
}

fn main() -> unit {
    let none = Array<u16,0>{};
    let one = Array<u16,1>{u16(500)};
    let many = Array<u16,5>{u16(1), u16(2), u16(300), u16(4), u16(5)};
    let pair = Array<u16,2>{u16(8), u16(9)};
    let a = loan_write(none) { |w| let s = array_span(w); reverse_if(s, true) };
    let b = loan_write(one) { |w| let s = array_span(w); reverse_if(s, true) };
    let c = loan_write(many) { |w| let s = array_span(w); reverse_if(s, true) };
    let d = loan_write(pair) { |w| let s = array_span(w); reverse_if(s, true) };
    let e = loan_write(pair) { |w| let s = array_span(w); reverse_if(s, false) };
    let one0 = loan_read(one) { |r| let s = array_span(r); read(element(s, usize(0))) };
    let m0 = loan_read(many) { |r| let s = array_span(r); read(element(s, usize(0))) };
    let m1 = loan_read(many) { |r| let s = array_span(r); read(element(s, usize(1))) };
    let m2 = loan_read(many) { |r| let s = array_span(r); read(element(s, usize(2))) };
    let m3 = loan_read(many) { |r| let s = array_span(r); read(element(s, usize(3))) };
    let m4 = loan_read(many) { |r| let s = array_span(r); read(element(s, usize(4))) };
    let p0 = loan_read(pair) { |r| let s = array_span(r); read(element(s, usize(0))) };
    let p1 = loan_read(pair) { |r| let s = array_span(r); read(element(s, usize(1))) };
    assert(a == usize(0));
    assert(b == usize(0));
    assert(c == usize(2));
    assert(d == usize(1));
    assert(e == usize(2));
    assert(one0 == u16(500));
    assert(m0 == u16(5));
    assert(m1 == u16(4));
    assert(m2 == u16(300));
    assert(m3 == u16(2));
    assert(m4 == u16(1));
    assert(p0 == u16(9));
    assert(p1 == u16(8));
    unit
}
