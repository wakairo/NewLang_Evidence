fn main() -> unit {
    let a = Array<m32,4>{m32(3), m32(5), m32(7), m32(4294967295)};
    let r = loan_read(a) { |ra|
        let s = array_span(ra);
        loop (i = usize(0), acc = m32(0)) {
            if (i < len(s)) {
                let e = element(s, i);
                let x = read(e);
                continue(i + usize(1), acc + x);
            } else {
                break acc;
            }
        }
    };
    assert(r == m32(14));
    unit
}
