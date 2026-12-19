sum Mark { Present(u8), Missing }
fn relay(packet: Mark) -> Mark { packet }

fn inspect(table: Array<Mark,2>) -> u8 {
    let token = loan_read(table) { |root|
        let window = array_span(root);
                    let packet = relay(read(element(window, usize(1))));
            match packet { Present(value) => { value }, Missing => { u8(79) } }
            };
    let report = if (token == u8(11)) { Mark::Missing } else { Mark::Present(token) };
    match report { Present(value) => { value }, Missing => { u8(79) } }
}

fn main() -> unit {
    let table = Array<Mark,2>{ Mark::Missing, Mark::Present(u8(47)) };
    assert(inspect(table) == u8(47));
    unit
}
