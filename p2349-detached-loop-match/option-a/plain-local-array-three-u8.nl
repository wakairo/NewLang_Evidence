fn value() -> u8 {
    let values = Array<u8,3>{u8(57), u8(61), u8(29)};
    u8(39)
}
fn main() -> unit {
    let got = value();
    assert(got == u8(39));
    unit
}
