fn shift_count(route: u8) -> u8 {
    let value = if (route == u8(0)) {
        u8(13)
    } else {
        u8(246)
    };
    assert(value <= u8(246));
    let raised = value + u8(9);
    assert(raised >= u8(22));
    let actual = raised;
    actual - u8(22)
}

fn main() -> unit {
    let low = shift_count(u8(0));
    assert(low == u8(0));
    let high = shift_count(u8(1));
    assert(high == u8(233));
    unit
}
