fn value(values: Array<u8,1>) -> u8 {
    u8(39)
}
fn main() -> unit {
    let values = Array<u8,1>{u8(57)};
    let got = value(values);
    assert(got == u8(39));
    unit
}
