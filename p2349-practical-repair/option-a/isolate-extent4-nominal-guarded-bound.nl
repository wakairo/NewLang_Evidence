sum Mark { Present(u8), Missing }

fn inspect(table: Array<Mark,4>, offset: usize) -> u8 {
    let token = loan_read(table) { |root|
        let window = array_span(root);
        if (offset < len(window)) {
            let packet = read(element(window, offset));
            match packet { Present(value) => { value }, Missing => { u8(79) } }
        } else { u8(11) }
    };
    let report = if (token == u8(11)) { Mark::Missing } else { Mark::Present(token) };
    match report { Present(value) => { value }, Missing => { u8(79) } }
}

fn main() -> unit {
    let table = Array<Mark,4>{ Mark::Missing, Mark::Present(u8(47)), Mark::Missing, Mark::Missing };
    assert(inspect(table, usize(1)) == u8(47));
    assert(inspect(table, usize(0)) == u8(79));
    assert(inspect(table, usize(4)) == u8(79));
    unit
}
