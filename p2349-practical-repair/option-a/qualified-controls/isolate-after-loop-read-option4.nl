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
    let result_1 = inspect(table, usize(1));
    assert(result_1 == u8(47));
    let result_2 = inspect(table, usize(0));
    assert(result_2 == u8(79));
    let result_3 = inspect(table, usize(4));
    assert(result_3 == u8(79));
    unit
}
