fn add_cap(a: usize, b: usize) -> usize {
    if (a <= usize(1000000)) {
        if (b <= usize(1000000)) { a + b } else { usize(999999999) }
    } else { usize(999999999) }
}
export(c) fn run(nonnull s: span<read,u8>, x: u8) -> usize {
    let a = Array<Option<u8>,4>{Option<u8>::None, Option<u8>::Some(x), Option<u8>::Some(u8(3)), Option<u8>::None};
    let got = loan_write(a) { |w|
        let t = array_span(w);
        let p = match element(t, usize(0)) { None => { usize(1) }, Some(v) => { let old = read(v); store(v, u8(9)); usize(old) }, };
        let q = match element(t, usize(1)) { None => { usize(1) }, Some(v) => { let old = read(v); store(v, u8(9)); usize(old) }, };
        store(element(t, usize(3)), Option<u8>::Some(u8(20)));
        let u = match element(t, usize(3)) { None => { usize(1) }, Some(v) => { let old = read(v); store(v, u8(9)); usize(old) }, };
        add_cap(add_cap(p, q), u)
    };
    let after = loan_read(a) { |r|
        match read(element(array_span(r), usize(1))) {
            None => { usize(0) },
            Some(v) => { usize(v) },
        }
    };
    let part = add_cap(got, len(s));
    add_cap(part, if (after == usize(9)) { usize(1000) } else { usize(0) })
}
