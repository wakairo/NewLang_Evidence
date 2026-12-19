fn select(packet: Option<u8>) -> u8 {
    match packet { Some(value) => { value }, None => { u8(79) } }
}

fn inspect(table: Array<Option<u8>,4>, offset: usize) -> u8 {
    let token = loan_read(table) { |root|
        let window = array_span(root);
        loop (cursor = offset) {
            if (cursor < len(window)) {
                let picked = select(read(element(window, cursor)));
                break picked;
            } else {
                break u8(11);
            }
        }
    };
    let report = Option<u8>::Some(token);
    match report { Some(value) => { value }, None => { u8(101) } }
}

fn main() -> unit {
    let table = Array<Option<u8>,4>{Option<u8>::None, Option<u8>::Some(u8(47)), Option<u8>::None, Option<u8>::None};
    let present = inspect(table, usize(1));
    let missing = inspect(table, usize(0));
    let outside = inspect(table, usize(4));
    assert(present == u8(47));
    assert(missing == u8(79));
    assert(outside == u8(11));
    unit
}
