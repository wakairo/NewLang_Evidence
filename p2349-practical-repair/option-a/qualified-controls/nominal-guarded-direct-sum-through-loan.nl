sum Mark { Present(u8), Missing }

fn inspect(table: Array<Mark,2>, offset: usize) -> u8 {
    let report = loan_read(table) { |root|
        let window = array_span(root);
        if (offset < len(window)) {
            let packet = read(element(window, offset));
            match packet {
                Present(value) => { Mark::Present(value) }, Missing => { Mark::Missing }
            }
        } else { Mark::Missing }
    };
    match report { Present(value) => { value }, Missing => { u8(79) } }
}

fn main() -> unit {
    let table = Array<Mark,2>{ Mark::Missing, Mark::Present(u8(47)) };
    let result_1 = inspect(table, usize(1));
    assert(result_1 == u8(47));
    let result_2 = inspect(table, usize(0));
    assert(result_2 == u8(79));
    let result_3 = inspect(table, usize(2));
    assert(result_3 == u8(79));
    unit
}
