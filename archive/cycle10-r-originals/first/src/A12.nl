fn peek(s: span<read,u8>, i: usize) -> u8 {
    let e = element(s, i);
    read(e)
}
fn main() -> unit {
    let a = Array<u8,4>{u8(4), u8(9), u8(6), u8(8)};
    let i = usize(2);
    let v = loan_read(a) { |r|
        let s = array_span(r);
        if (i < len(s)) {
            peek(s, i)
        } else {
            u8(255)
        }
    };
    assert(v == u8(6));
    unit
}
