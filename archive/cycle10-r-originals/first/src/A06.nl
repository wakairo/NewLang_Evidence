fn fill(d: span<write,u8>, v: u8) -> unit {
    loop (i = usize(0)) {
        if (i < len(d)) {
            let e = element(d, i);
            store(e, v);
            continue(i + usize(1));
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
    let a = Array<u8,4>{u8(1), u8(2), u8(3), u8(4)};
    loan_write(a) { |w|
        let s = array_span(w);
        let t = subspan(s, usize(1), usize(2));
        fill(t, u8(9))
    };
    let v0 = at4(a, usize(0));
    let v1 = at4(a, usize(1));
    let v2 = at4(a, usize(2));
    let v3 = at4(a, usize(3));
    assert(v0 == u8(1));
    assert(v1 == u8(9));
    assert(v2 == u8(9));
    assert(v3 == u8(4));
    unit
}
