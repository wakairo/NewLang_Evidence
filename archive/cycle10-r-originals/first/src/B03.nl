fn pick(a: Array<u8,8>, off: usize, i: usize) -> u8 {
    if (off <= usize(8)) {
        let space = usize(8) - off;
        let o = Option<usize>::Some(space);
        match o {
            Some(room) => {
                if (i < room) {
                    let k = off + i;
                    loan_read(a) { |r|
                        let s = array_span(r);
                        let e = element(s, k);
                        read(e)
                    }
                } else {
                    u8(254)
                }
            },
            None => { u8(253) },
        }
    } else {
        u8(255)
    }
}
fn main() -> unit {
    let a = Array<u8,8>{u8(10), u8(11), u8(12), u8(13), u8(14), u8(15), u8(16), u8(17)};
    let v0 = pick(a, usize(3), usize(2));
    let v1 = pick(a, usize(3), usize(4));
    let v2 = pick(a, usize(3), usize(5));
    let v3 = pick(a, usize(8), usize(0));
    let v4 = pick(a, usize(9), usize(0));
    assert(v0 == u8(15));
    assert(v1 == u8(17));
    assert(v2 == u8(254));
    assert(v3 == u8(254));
    assert(v4 == u8(255));
    unit
}
