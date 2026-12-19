fn relay(packet: Option<u8>) -> Option<u8> { packet }

fn inspect(table: Array<Option<u8>,2>) -> u8 {
    let token = loan_read(table) { |root|
        let window = array_span(root);
                    let packet = relay(read(element(window, usize(1))));
            match packet { Some(value) => { value }, None => { u8(79) } }
            };
    let report = if (token == u8(11)) { Option<u8>::None } else { Option<u8>::Some(token) };
    match report { Some(value) => { value }, None => { u8(79) } }
}

fn main() -> unit {
    let table = Array<Option<u8>,2>{ Option<u8>::None, Option<u8>::Some(u8(47)) };
    assert(inspect(table) == u8(47));
    unit
}
