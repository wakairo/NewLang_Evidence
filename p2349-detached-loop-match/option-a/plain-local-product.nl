struct Record { a: u8 }
fn value() -> u8 {
    let values = Record{a: u8(57)};
    u8(39)
}
fn main() -> unit {
    let got = value();
    assert(got == u8(39));
    unit
}
