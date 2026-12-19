fn accept(value: u8) -> u8 { value }
fn observe(input: Array<u8,4>, index: usize, value: u8) -> u8 {
    accept(loan_read(input) { |root| value })
}
fn main() -> unit {
    let obtained = observe(Array<u8,4>{u8(19), u8(37), u8(73), u8(81)}, usize(2), u8(19));
    assert(obtained == u8(19));
    unit
}
