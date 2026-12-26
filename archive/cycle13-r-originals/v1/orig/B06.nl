fn put_pair(dst: span<write,u8>, at: usize, run: u8, v: u8) -> Option<usize> {
    let cap = len(dst);
    if (at < cap) {
        let second = at + usize(1);
        if (second < cap) {
            store(element(dst, at), run);
            store(element(dst, second), v);
            Option<usize>::Some(second + usize(1))
        } else {
            Option<usize>::None
        }
    } else {
        Option<usize>::None
    }
}

fn rle_encode(dst: span<write,u8>, src: span<read,u8>) -> Option<usize> {
    let n = len(src);
    loop (i = usize(0), out = usize(0), run = u8(0), prev = u8(0)) {
        if (i < n) {
            let c = read(element(src, i));
            if (run == u8(0)) {
                continue(i + usize(1), out, u8(1), c);
            } else {
                if (c == prev && run < u8(255)) {
                    continue(i + usize(1), out, run + u8(1), prev);
                } else {
                    match put_pair(dst, out, run, prev) {
                        None => { return Option<usize>::None; },
                        Some(next) => { continue(i + usize(1), next, u8(1), c); },
                    }
                }
            }
        } else {
            if (run == u8(0)) {
                return Option<usize>::Some(out);
            } else {
                return put_pair(dst, out, run, prev);
            }
        }
    }
}
fn main() -> unit {
    let s0 = Array<u8,6>{u8(97), u8(97), u8(97), u8(98), u8(99), u8(99)};
    let d0 = Array<u8,6>{u8(0), u8(0), u8(0), u8(0), u8(0), u8(0)};
    let e0 = loan_write(d0) { |w| loan_read(s0) { |r| rle_encode(array_span(w), array_span(r)) } };
    let n0 = match e0 {
        None => { usize(99) },
        Some(k) => { k },
    };
    assert(n0 == usize(6));
    let d00 = loan_read(d0) { |r| let s = array_span(r); read(element(s, usize(0))) };
    assert(d00 == u8(3));
    let d01 = loan_read(d0) { |r| let s = array_span(r); read(element(s, usize(1))) };
    assert(d01 == u8(97));
    let d02 = loan_read(d0) { |r| let s = array_span(r); read(element(s, usize(2))) };
    assert(d02 == u8(1));
    let d03 = loan_read(d0) { |r| let s = array_span(r); read(element(s, usize(3))) };
    assert(d03 == u8(98));
    let d04 = loan_read(d0) { |r| let s = array_span(r); read(element(s, usize(4))) };
    assert(d04 == u8(2));
    let d05 = loan_read(d0) { |r| let s = array_span(r); read(element(s, usize(5))) };
    assert(d05 == u8(99));
    let s1 = Array<u8,0>{};
    let d1 = Array<u8,1>{u8(0)};
    let e1 = loan_write(d1) { |w| loan_read(s1) { |r| rle_encode(array_span(w), array_span(r)) } };
    let n1 = match e1 {
        None => { usize(99) },
        Some(k) => { k },
    };
    assert(n1 == usize(0));
    let d10 = loan_read(d1) { |r| let s = array_span(r); read(element(s, usize(0))) };
    assert(d10 == u8(0));
    let s2 = Array<u8,2>{u8(97), u8(98)};
    let d2 = Array<u8,3>{u8(0), u8(0), u8(0)};
    let e2 = loan_write(d2) { |w| loan_read(s2) { |r| rle_encode(array_span(w), array_span(r)) } };
    let n2 = match e2 {
        None => { usize(99) },
        Some(k) => { k },
    };
    assert(n2 == usize(99));
    let d20 = loan_read(d2) { |r| let s = array_span(r); read(element(s, usize(0))) };
    assert(d20 == u8(1));
    let d21 = loan_read(d2) { |r| let s = array_span(r); read(element(s, usize(1))) };
    assert(d21 == u8(97));
    let d22 = loan_read(d2) { |r| let s = array_span(r); read(element(s, usize(2))) };
    assert(d22 == u8(0));
    unit
}
