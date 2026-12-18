fn main() -> unit {
    let initial = Option<u8>::Some(u8(9));
    let slots = Array<Option<u8>,4>{
        initial, Option<u8>::None, Option<u8>::None, Option<u8>::None,
    };
    let selected = loan_read(slots) { |locked|
        let window = span(locked);
        read(array_element(window, usize(0)))
    };
    let n = match selected { None => { u8(0) }, Some(value) => { value }, };
    assert(n == u8(9));
    unit
}
