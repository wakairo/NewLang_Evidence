fn value() -> u8 {
    let values = Array<u8,1>{u8(57)};
    u8(39)
}
fn main() -> unit {
    let got = value();
    assert(got == u8(39));
    unit
}
