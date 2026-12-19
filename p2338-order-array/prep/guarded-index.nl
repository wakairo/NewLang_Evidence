fn select(input: Array<u8,2>, index: usize) -> u8 {
    loan_read(input) { |parent|
        let window = array_span(parent);
        if (index < len(window)) { read(element(window, index)) } else { u8(0) }
    }
}
fn main() -> unit {
    let input = Array<u8,2>{u8(72), u8(203)};
    assert(select(input, usize(0)) == u8(72));
    assert(select(input, usize(1)) == u8(203));
    assert(select(input, usize(2)) == u8(0));
    unit
}
