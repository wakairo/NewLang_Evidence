fn value() -> usize {
    let values = Array<u8,1>{u8(57)};
    usize(39)
}
fn main() -> unit {
    let got = value();
    assert(got == usize(39));
    unit
}
