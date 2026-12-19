fn inspect(table: Array<Option<u8>,4>, offset: usize) -> u8 {
    let token = loan_read(table) { |root|
        let window = array_span(root);
        if (offset < len(window)) {
            let packet = read(element(window, offset));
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
