fn inspect(table: Array<Result<u8,u8>,2>, offset: usize) -> u8 {
    let report = loan_read(table) { |root|
        let window = array_span(root);
        if (offset < len(window)) {
            let packet = read(element(window, offset));
            match packet {
                Ok(value) => { Result<u8,u8>::Ok(value) }, Err(fallback) => { Result<u8,u8>::Err(fallback) }
            }
        } else { Result<u8,u8>::Err(u8(79)) }
    };
    match report { Ok(value) => { value }, Err(fallback) => { fallback } }
}

fn main() -> unit {
    let table = Array<Result<u8,u8>,2>{ Result<u8,u8>::Err(u8(79)), Result<u8,u8>::Ok(u8(47)) };
    let result_1 = inspect(table, usize(1));
    assert(result_1 == u8(47));
    let result_2 = inspect(table, usize(0));
    assert(result_2 == u8(79));
    let result_3 = inspect(table, usize(2));
    assert(result_3 == u8(79));
    unit
}
