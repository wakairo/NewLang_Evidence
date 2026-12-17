fn ratio(requested: u8) -> u8 {
    let denominator = if (requested == u8(0)) {
        u8(7)
    } else {
        requested
    };
    assert(denominator != u8(0));
    let actual = denominator;
    u8(97) / actual
}

fn main() -> unit {
    let zero = ratio(u8(0));
    assert(zero == u8(13));
    let five = ratio(u8(5));
    assert(five == u8(19));
    let eleven = ratio(u8(11));
    assert(eleven == u8(8));
    unit
}
