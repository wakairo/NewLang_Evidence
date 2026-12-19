fn relay(packet: Result<u8,u8>) -> Result<u8,u8> { packet }

fn inspect(table: Array<Result<u8,u8>,2>, offset: usize) -> u8 {
    let token = loan_read(table) { |root|
        let window = array_span(root);
        if (offset < len(window)) {
            let packet = relay(read(element(window, offset)));
            match packet { Ok(value) => { value }, Err(fallback) => { fallback } }
        } else { u8(11) }
    };
    let report = if (token == u8(11)) { Result<u8,u8>::Err(u8(79)) } else { Result<u8,u8>::Ok(token) };
    match report { Ok(value) => { value }, Err(fallback) => { fallback } }
}

fn main() -> unit {
    let table = Array<Result<u8,u8>,2>{ Result<u8,u8>::Err(u8(79)), Result<u8,u8>::Ok(u8(47)) };
    assert(inspect(table, usize(1)) == u8(47));
    assert(inspect(table, usize(0)) == u8(79));
    assert(inspect(table, usize(2)) == u8(79));
    unit
}
