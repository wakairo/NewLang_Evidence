fn identity(value: u8) -> u8 { value }
fn as_index(value: u8) -> usize { usize(value) }
fn observe(input: Array<u8,4>, index: usize, value: u8, limit: usize) -> usize {
    as_index(loan_read(input) { |root| read(element(array_span(root), index)) })
}
fn main() -> unit {
    let observed0 = observe(Array<u8,4>{u8(19), u8(37), u8(73), u8(81)}, usize(2), u8(19), usize(75));
    assert(observed0 == usize(73));
    unit
}
