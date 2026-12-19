fn value() -> u8 {
    let values = Array<Option<u8>,2>{Option<u8>::Some(u8(57)), Option<u8>::None};
    u8(39)
}
fn main() -> unit {
    let got = value();
    assert(got == u8(39));
    unit
}
