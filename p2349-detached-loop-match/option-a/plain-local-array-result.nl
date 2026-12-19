fn prepare() -> Array<u8,1> {
    let values = Array<u8,1>{u8(57)};
    values
}
fn main() -> unit {
    let values = prepare();
    let got = loan_read(values) { |root| read(element(array_span(root), usize(0))) };
    assert(got == u8(57));
    unit
}
