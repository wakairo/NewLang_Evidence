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
    let a = Array<m32,4>{m32(3), m32(5), m32(7), m32(4294967295)};
    let r = loan_read(a) { |ra|
        let s = array_span(ra);
        let t = subspan(s, usize(1), usize(2));
        total(t)
    };
    assert(r == m32(12));
    unit
}
