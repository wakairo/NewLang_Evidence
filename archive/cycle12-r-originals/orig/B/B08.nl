fn settle(s: span<write,u32>, start: usize) -> unit {
    if (start < len(s)) {
        let x = read(element(s, start));
        let slot_at = loop (at = start) {
            if (at > usize(0)) {
                let before = at - usize(1);
                let v = read(element(s, before));
                if (x < v) {
                    store(element(s, at), v);
                    continue(before);
                } else { break at; }
            } else { break at; }
        };
        store(element(s, slot_at), x)
    } else { }
}

fn sort(s: span<write,u32>) -> unit {
    loop (i = usize(0)) {
        if (i < len(s)) {
            settle(s, i);
            continue(i + usize(1));
        } else { return unit; }
    }
}

fn main() -> unit {
    let none = Array<u32,0>{};
    let one = Array<u32,1>{u32(5)};
    let many = Array<u32,5>{u32(40), u32(10), u32(50), u32(10), u32(20)};
    loan_write(none) { |w| let s = array_span(w); sort(s) };
    loan_write(one) { |w| let s = array_span(w); sort(s) };
    loan_write(many) { |w| let s = array_span(w); sort(s) };
    let one0 = loan_read(one) { |r| let s = array_span(r); read(element(s, usize(0))) };
    let m0 = loan_read(many) { |r| let s = array_span(r); read(element(s, usize(0))) };
    let m1 = loan_read(many) { |r| let s = array_span(r); read(element(s, usize(1))) };
    let m2 = loan_read(many) { |r| let s = array_span(r); read(element(s, usize(2))) };
    let m3 = loan_read(many) { |r| let s = array_span(r); read(element(s, usize(3))) };
    let m4 = loan_read(many) { |r| let s = array_span(r); read(element(s, usize(4))) };
    assert(one0 == u32(5));
    assert(m0 == u32(10));
    assert(m1 == u32(10));
    assert(m2 == u32(20));
    assert(m3 == u32(40));
    assert(m4 == u32(50));
    unit
}
