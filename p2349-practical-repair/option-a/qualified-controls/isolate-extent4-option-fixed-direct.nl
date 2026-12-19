fn inspect(table: Array<Option<u8>,4>) -> u8 {
    let token = loan_read(table) { |root|
        let window = array_span(root);
                    match read(element(window, usize(1))) { Some(value) => { value }, None => { u8(79) } }
            };
    let report = if (token == u8(11)) { Option<u8>::None } else { Option<u8>::Some(token) };
    match report { Some(value) => { value }, None => { u8(79) } }
}

fn main() -> unit {
    let table = Array<Option<u8>,4>{ Option<u8>::None, Option<u8>::Some(u8(47)), Option<u8>::None, Option<u8>::None };
    let result_1 = inspect(table);
    assert(result_1 == u8(47));
    unit
}
