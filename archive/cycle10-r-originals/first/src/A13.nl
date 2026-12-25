fn peek(s: span<read,u8>, i: usize) -> u8 {
    if (i < len(s)) {
        let e = element(s, i);
        read(e)
    } else {
        u8(255)
    }
}
fn main() -> unit {
    let a = Array<u8,4>{u8(4), u8(9), u8(6), u8(8)};
    let v = loan_read(a) { |r|
        let s = array_span(r);
        peek(s, usize(2))
    };
    let out = loan_read(a) { |r|
        let s = array_span(r);
        peek(s, usize(4))
    };
    assert(v == u8(6));
    assert(out == u8(255));
    unit
}
