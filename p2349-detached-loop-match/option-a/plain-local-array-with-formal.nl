fn value(x: u8) -> u8 {
    let values = Array<u8,1>{u8(57)};
    x
}
fn main() -> unit {
    let got = value(u8(39));
    assert(got == u8(39));
    unit
}
