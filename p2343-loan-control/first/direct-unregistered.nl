fn accept(value: u8) -> u8 { value }
fn observe(input: Array<u8,4>, index: usize, value: u8) -> u8 {
    unknown_helper(loan_read(input) { |root| let view = array_span(root); if (index < len(view)) { read(element(view, index)) } else { u8(0) } })
}
fn main() -> unit {
    let obtained = observe(Array<u8,4>{u8(19), u8(37), u8(73), u8(81)}, usize(2), u8(19));
    assert(obtained == u8(73));
    unit
}
