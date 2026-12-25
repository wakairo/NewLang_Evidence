fn kind(o: Option<span<read,u8>>) -> u8 {
    match o {
        None => { u8(0) },
        Some(s) => {
            if (usize(0) < len(s)) {
                let e = element(s, usize(0));
                read(e)
            } else {
                u8(1)
            }
        },
    }
}
fn main() -> unit {
    let a = Array<u8,2>{u8(42), u8(43)};
    let absent = kind(Option<span<read,u8>>::None);
    let empty = loan_read(a) { |r|
        let s = array_span(r);
        let t = subspan(s, usize(2), usize(0));
        kind(Option<span<read,u8>>::Some(t))
    };
    let full = loan_read(a) { |r|
        let s = array_span(r);
        kind(Option<span<read,u8>>::Some(s))
    };
    assert(absent == u8(0));
    assert(empty == u8(1));
    assert(full == u8(42));
    unit
}
