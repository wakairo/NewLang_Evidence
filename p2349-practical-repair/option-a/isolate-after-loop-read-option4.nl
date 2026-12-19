fn observe(input: Option<u8>) -> u8 {
    match input { Some(value) => { value }, None => { u8(79) } }
}

fn inspect(table: Array<Option<u8>,4>, offset: usize) -> u8 {
    let token = loan_read(table) { |root|
        let window = array_span(root);
        let start = loop (cursor = offset) {
            if (cursor < len(window)) {
                let seen = observe(read(element(window, cursor)));
                if (seen == u8(0)) { continue(cursor + usize(1)); }
                else { break cursor; }
            } else { break cursor; }
        };
        if (start < len(window)) {
            let packet = read(element(window, start));
            match packet { Some(value) => { value }, None => { u8(79) } }
        } else { u8(11) }
    };
    let report = if (token == u8(11)) { Option<u8>::None } else { Option<u8>::Some(token) };
    match report { Some(value) => { value }, None => { u8(79) } }
}

fn main() -> unit {
    let table = Array<Option<u8>,4>{ Option<u8>::None, Option<u8>::Some(u8(47)), Option<u8>::None, Option<u8>::None };
    assert(inspect(table, usize(1)) == u8(47));
    assert(inspect(table, usize(0)) == u8(79));
    assert(inspect(table, usize(4)) == u8(79));
    unit
}
