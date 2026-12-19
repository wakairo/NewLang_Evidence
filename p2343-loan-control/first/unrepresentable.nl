fn report(input: Array<u8,4>, wide: usize) -> u8 {
    loan_read(input) { |root| u8(wide) }
}
fn main() -> unit {
    let result = report(Array<u8,4>{u8(9), u8(10), u8(12), u8(13)}, usize(256));
    result;
    unit
}
