fn adler32(adler: u32, buf: Option<span<read,u8>>) -> u32 {
    match buf {
        None => { u32(1) },
        Some(s) => {
            let low = adler % u32(65536);
            let high = adler / u32(65536);
            loop (i = usize(0), a = low, b = high) {
                let a0 = a % u32(65521);
                let b0 = b % u32(65521);
                if (i < len(s)) {
                    let e = element(s, i);
                    let x = read(e);
                    let a1 = a0 + u32(x);
                    let a2 = a1 % u32(65521);
                    let b1 = b0 + a2;
                    let b2 = b1 % u32(65521);
                    continue(i + usize(1), a2, b2);
                } else {
                    let top = b0 * u32(65536);
                    break top + a0;
                }
            }
        },
    }
}
fn main() -> unit {
    let text = Array<u8,9>{u8(87), u8(105), u8(107), u8(105), u8(112), u8(101), u8(100), u8(105), u8(97)};
    let ff = Array<u8,2>{u8(255), u8(255)};
    let first = adler32(u32(0), Option<span<read,u8>>::None);
    let whole = loan_read(text) { |r|
        let s = array_span(r);
        adler32(u32(1), Option<span<read,u8>>::Some(s))
    };
    let split = loan_read(text) { |r|
        let s = array_span(r);
        let x = subspan(s, usize(0), usize(4));
        let y = subspan(s, usize(4), usize(5));
        let part = adler32(u32(1), Option<span<read,u8>>::Some(x));
        adler32(part, Option<span<read,u8>>::Some(y))
    };
    let same = loan_read(text) { |r|
        let s = array_span(r);
        let z = subspan(s, usize(9), usize(0));
        adler32(u32(300286872), Option<span<read,u8>>::Some(z))
    };
    let edge = loan_read(ff) { |r|
        let s = array_span(r);
        adler32(u32(4293984240), Option<span<read,u8>>::Some(s))
    };
    assert(first == u32(1));
    assert(whole == u32(300286872));
    assert(split == u32(300286872));
    assert(same == u32(300286872));
    assert(edge == u32(49938941));
    unit
}
