fn narrow_offset(sample: i32) -> u16 {
    if (sample < i32(2)) {
        return u16(17);
    } else {
        unit
    };
    if (sample > i32(65538)) {
        return u16(17);
    } else {
        unit
    };
    let offset = sample - i32(3);
    let snapshot = offset;
    u16(snapshot)
}

fn main() -> unit {
    let low = narrow_offset(i32(3));
    assert(low == u16(0));
    let high = narrow_offset(i32(65538));
    assert(high == u16(65535));
    let below = narrow_offset(i32(2));
    assert(below == u16(17));
    let above = narrow_offset(i32(65539));
    assert(above == u16(17));
}
