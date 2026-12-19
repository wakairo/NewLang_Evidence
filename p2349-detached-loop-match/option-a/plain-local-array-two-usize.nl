fn value() -> u8 {
    let values = Array<usize,2>{usize(57), usize(61)};
    u8(39)
}
fn main() -> unit {
    let got = value();
    assert(got == u8(39));
    unit
}
