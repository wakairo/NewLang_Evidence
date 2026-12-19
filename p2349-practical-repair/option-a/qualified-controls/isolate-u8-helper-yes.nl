fn classify(input: u8) -> Option<u8> {
    if (input == u8(0)) { Option<u8>::None } else { Option<u8>::Some(input) }
}
fn inspect(table: Array<u8,2>) -> u8 {
    let token = loan_read(table) { |root|
        let window = array_span(root);
        let packet = classify(read(element(window, usize(1))));
        match packet { Some(value) => { value }, None => { u8(79) } }
    };
    let report = Option<u8>::Some(token);
    match report { Some(value) => { value }, None => { u8(79) } }
}
fn main() -> unit {
    let table = Array<u8,2>{ u8(2), u8(47) };
    let result_1 = inspect(table);
    assert(result_1 == u8(47));
    unit
}
