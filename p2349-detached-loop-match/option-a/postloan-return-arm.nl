fn scan(data: Array<Option<u8>,2>, start: usize) -> u8 {
    loop (offset = start) {
        let classified = loan_read(data) { |root|
            let view = array_span(root);
            if (offset < len(view)) {
                match read(element(view, offset)) {
                    Some(payload) => { Option<u8>::Some(payload) },
                    None => { Option<u8>::None },
                }
            } else { Option<u8>::None }
        };
        let byte = match classified {
            Some(payload) => { return payload; },
            None => { u8(0) },
        };
        if (offset < usize(2)) {
            if (byte == u8(0)) { continue(offset + usize(1)); } else { break byte; }
        } else { break u8(211); }
    }
}

fn main() -> unit {
    let data = Array<Option<u8>,2>{Option<u8>::None, Option<u8>::Some(u8(73))};
    let present = scan(data, usize(0));
    let short = scan(data, usize(2));
    assert(present == u8(73));
    assert(short == u8(211));
    unit
}
