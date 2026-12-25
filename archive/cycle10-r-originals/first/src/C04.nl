fn digit(c: u8) -> Option<u8> {
    if (c >= u8(48) && c <= u8(57)) {
        Option<u8>::Some(c - u8(48))
    } else {
        if (c >= u8(65) && c <= u8(70)) {
            Option<u8>::Some(c - u8(55))
        } else {
            if (c >= u8(97) && c <= u8(102)) {
                Option<u8>::Some(c - u8(87))
            } else {
                Option<u8>::None
            }
        }
    }
}
fn hex2bin(dst: span<write,u8>, src: span<read,u8>) -> i32 {
    loop (i = usize(0), j = usize(0)) {
        if (i < len(dst)) {
            if (j < len(src)) {
                let j1 = j + usize(1);
                if (j1 < len(src)) {
                    let eh = element(src, j);
                    let chi = read(eh);
                    let hi = match digit(chi) {
                        Some(v) => { v },
                        None => { return i32(-22); },
                    };
                    let el = element(src, j1);
                    let clo = read(el);
                    let lo = match digit(clo) {
                        Some(v) => { v },
                        None => { return i32(-22); },
                    };
                    let top = u32(hi) * u32(16);
                    let both = top + u32(lo);
                    if (both <= u32(255)) {
                        let to = element(dst, i);
                        store(to, u8(both));
                        continue(i + usize(1), j1 + usize(1));
                    } else {
                        return i32(-22);
                    }
                } else {
                    return i32(-22);
                }
            } else {
                return i32(-22);
            }
        } else {
            break i32(0);
        }
    }
}
fn at4(a: Array<u8,4>, i: usize) -> u8 {
    loan_read(a) { |r|
        let s = array_span(r);
        if (i < len(s)) {
            let e = element(s, i);
            read(e)
        } else {
            u8(255)
        }
    }
}
fn main() -> unit {
    let a = Array<u8,4>{u8(1), u8(2), u8(3), u8(4)};
    let good = Array<u8,6>{u8(48), u8(57), u8(97), u8(70), u8(102), u8(69)};
    let bad = Array<u8,6>{u8(55), u8(102), u8(52), u8(103), u8(48), u8(48)};
    let zero = loan_write(a) { |w|
        loan_read(bad) { |r|
            let whole = array_span(w);
            let d = subspan(whole, usize(0), usize(0));
            let s = array_span(r);
            hex2bin(d, s)
        }
    };
    let ok = loan_write(a) { |w|
        loan_read(good) { |r|
            let whole = array_span(w);
            let d = subspan(whole, usize(0), usize(3));
            let s = array_span(r);
            hex2bin(d, s)
        }
    };
    let b = a;
    let ng = loan_write(b) { |w|
        loan_read(bad) { |r|
            let whole = array_span(w);
            let d = subspan(whole, usize(0), usize(3));
            let s = array_span(r);
            hex2bin(d, s)
        }
    };
    assert(zero == i32(0));
    assert(ok == i32(0));
    assert(ng == i32(-22));
    let a0 = at4(a, usize(0));
    let a1 = at4(a, usize(1));
    let a2 = at4(a, usize(2));
    let a3 = at4(a, usize(3));
    assert(a0 == u8(9));
    assert(a1 == u8(175));
    assert(a2 == u8(254));
    assert(a3 == u8(4));
    let b0 = at4(b, usize(0));
    let b1 = at4(b, usize(1));
    let b2 = at4(b, usize(2));
    let b3 = at4(b, usize(3));
    assert(b0 == u8(127));
    assert(b1 == u8(175));
    assert(b2 == u8(254));
    assert(b3 == u8(4));
    unit
}
