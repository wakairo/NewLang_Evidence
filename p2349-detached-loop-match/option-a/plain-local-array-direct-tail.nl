fn value() -> Array<u8,1> {
    Array<u8,1>{u8(57)}
}
fn main() -> unit {
    let values = value();
    let got = loan_read(values) { |root| read(element(array_span(root), usize(0))) };
    assert(got == u8(57));
    unit
}
