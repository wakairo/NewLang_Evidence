fn total(s: span<read,m32>) -> m32 {
    loop (i = usize(0), acc = m32(0)) {
        if (i < len(s)) {
            let e = element(s, i);
            let x = read(e);
            continue(i + usize(1), acc + x);
        } else {
            break acc;
        }
    }
}
fn main() -> unit {
    let none = Array<m32,0>{};
    let a = Array<m32,3>{m32(3), m32(5), m32(7)};
    let x = loan_read(none) { |r|
        let s = array_span(r);
        total(s)
    };
    let y = loan_read(a) { |r|
        let s = array_span(r);
        let t = subspan(s, usize(3), usize(0));
        total(t)
    };
    assert(x == m32(0));
    assert(y == m32(0));
    unit
}
