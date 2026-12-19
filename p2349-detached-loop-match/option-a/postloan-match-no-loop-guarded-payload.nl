fn scan(data: Array<Option<u8>,2>, start: usize) -> usize {
    let classified = loan_read(data) { |root|
        let view = array_span(root);
        if (start < len(view)) {
            match read(element(view, start)) {
                Some(payload) => { Option<usize>::Some(usize(payload)) },
                None => { Option<usize>::None },
            }
        } else { Option<usize>::None }
    };
    match classified { Some(payload) => { payload }, None => { start } }
}
fn main() -> unit {
    let data = Array<Option<u8>,2>{Option<u8>::None, Option<u8>::Some(u8(73))};
    let present = scan(data, usize(1));
    let short = scan(data, usize(2));
    assert(present == usize(73));
    assert(short == usize(2));
    unit
}
