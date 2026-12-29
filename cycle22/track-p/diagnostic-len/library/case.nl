struct Counts { len: u8 }

export(c) fn array_size() -> u8 {
    let x = Array<u8,2>{u8(1), u8(2)};
    let n = loan_read(x) { |r| len(array_span(r)) };
    u8(n)
}

export(c) fn field_size() -> u8 {
    let x = Counts{len: u8(7)};
    x@len
}

fn main() -> unit {
    let a = array_size();
    let b = field_size();
    assert(a == u8(2));
    assert(b == u8(7));
}
