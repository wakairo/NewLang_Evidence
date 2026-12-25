fn find(s: span<read,u8>, key: u8) -> usize {
    loop (i = usize(0)) {
        if (i < len(s)) {
            let e = element(s, i);
            let x = read(e);
            if (x == key) {
                return i;
            } else {
                continue(i + usize(1));
            }
        } else {
            break len(s);
        }
    }
}
fn main() -> unit {
    let a = Array<u8,4>{u8(4), u8(9), u8(6), u8(9)};
    let hit = loan_read(a) { |r|
        let s = array_span(r);
        find(s, u8(9))
    };
    let miss = loan_read(a) { |r|
        let s = array_span(r);
        find(s, u8(7))
    };
    assert(hit == usize(1));
    assert(miss == usize(4));
    unit
}
