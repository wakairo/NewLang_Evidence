sum Cell { Skip, Stop(u8), Octet(u8), End }
fn decode(cells: Array<Cell,4>, start: usize) -> u8 {
    loop () {
        let token = loan_read(cells) { |root|
            let window = array_span(root);
            if (start < len(window)) { read(element(window, start)) }
            else { Cell::End }
        };
        let byte = match token {
            Skip => { u8(241) },
            Stop(value) => { value },
            Octet(value) => { value },
            End => { u8(229) },
        };
        break byte;
    }
}
fn main() -> unit {
    let cells = Array<Cell,4>{Cell::Skip, Cell::Octet(u8(113)), Cell::Stop(u8(97)), Cell::End};
    let stepped = decode(cells, usize(0));
    let normal = decode(cells, usize(1));
    let stopped = decode(cells, usize(2));
    let end = decode(cells, usize(3));
    let short = decode(cells, usize(4));
    assert(stepped == u8(241));
    assert(normal == u8(113));
    assert(stopped == u8(97));
    assert(end == u8(229));
    assert(short == u8(229));
    unit
}
