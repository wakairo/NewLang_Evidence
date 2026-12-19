fn inspect(table: Array<Option<u8>,2>, offset: usize) -> u8 {
    let token = loan_read(table) { |root|
        let window = array_span(root);
        if (offset < len(window)) {
            match read(element(window, offset)) { Some(value) => { value }, None => { u8(79) } }
        } else { u8(11) }
    };
    let report = if (token == u8(11)) { Option<u8>::None } else { Option<u8>::Some(token) };
    match report { Some(value) => { value }, None => { u8(79) } }
}

fn main() -> unit {
    unit
}
