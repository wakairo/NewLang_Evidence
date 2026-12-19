fn scan(data: Array<Option<u8>,2>, start: usize) -> u8 {
    let classified = loan_read(data) { |root|
        let view = array_span(root);
        if (start < len(view)) { read(element(view, start)) } else { Option<u8>::None }
    };
    match classified { Some(payload) => { payload }, None => { u8(211) } }
}

fn main() -> unit {
    let data = Array<Option<u8>,2>{Option<u8>::None, Option<u8>::Some(u8(73))};
    let present = scan(data, usize(1));
    let short = scan(data, usize(2));
    assert(present == u8(73));
    assert(short == u8(211));
    unit
}
