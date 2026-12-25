fn increment(n: span<write,u8>) -> unit {
    loop (i = usize(0)) {
        if (i < len(n)) {
            let e = element(n, i);
            let x = read(e);
            if (x < u8(255)) {
                store(e, x + u8(1));
                return unit;
            } else {
                store(e, u8(0));
                continue(i + usize(1));
            }
        } else {
            break unit;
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
    let a = Array<u8,4>{u8(255), u8(255), u8(7), u8(1)};
    let b = Array<u8,4>{u8(255), u8(255), u8(255), u8(255)};
    loan_write(a) { |w|
        let s = array_span(w);
        let z = subspan(s, usize(0), usize(0));
        increment(z);
        increment(s)
    };
    loan_write(b) { |w|
        let s = array_span(w);
        increment(s)
    };
    let a0 = at4(a, usize(0));
    let a1 = at4(a, usize(1));
    let a2 = at4(a, usize(2));
    let a3 = at4(a, usize(3));
    assert(a0 == u8(0));
    assert(a1 == u8(0));
    assert(a2 == u8(8));
    assert(a3 == u8(1));
    let b0 = at4(b, usize(0));
    let b1 = at4(b, usize(1));
    let b2 = at4(b, usize(2));
    let b3 = at4(b, usize(3));
    assert(b0 == u8(0));
    assert(b1 == u8(0));
    assert(b2 == u8(0));
    assert(b3 == u8(0));
    unit
}
