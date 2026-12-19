fn observe(input: Option<u8>) -> u8 {
    match input { Some(value) => { value }, None => { u8(79) } }
}

fn inspect(table: Array<Option<u8>,4>, offset: usize) -> u8 {
    let token = loan_read(table) { |root|
        let window = array_span(root);
        let scanned = loop (cursor = offset) {
            if (cursor < len(window)) {
                let chosen = observe(read(element(window, cursor)));
                if (chosen == u8(0)) {
                    continue(cursor + usize(1));
                } else {
                    break chosen;
                }
            } else {
                break u8(11);
            }
        };
        scanned
    };
    let report = if (token == u8(11)) { Option<u8>::None } else { Option<u8>::Some(token) };
    match report { Some(value) => { value }, None => { u8(79) } }
}

fn main() -> unit {
    let table = Array<Option<u8>,4>{ Option<u8>::Some(u8(0)), Option<u8>::Some(u8(47)),
                                   Option<u8>::None, Option<u8>::None };
    assert(inspect(table, usize(0)) == u8(47));
    assert(inspect(table, usize(2)) == u8(79));
    assert(inspect(table, usize(4)) == u8(79));
    unit
}
