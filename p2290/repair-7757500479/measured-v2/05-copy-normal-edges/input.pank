fn narrow_on_edges(sample: i32, first_arm: bool) -> u16 {
    if (sample < i32(3)) {
        return u16(17);
    } else {
        unit
    };
    if (sample > i32(65539)) {
        return u16(17);
    } else {
        unit
    };
    let offset = sample - i32(3);
    if (first_arm) {
        if (offset > i32(65535)) {
            return u16(23);
        } else {
            unit
        };
    } else {
        if (offset > i32(65000)) {
            return u16(29);
        } else {
            unit
        };
    };
    let snapshot = offset;
    u16(snapshot)
}

fn main() -> unit {
    let first_limit = narrow_on_edges(i32(65538), i32(1) == i32(1));
    assert(first_limit == u16(65535));
    let second_limit = narrow_on_edges(i32(65003), i32(1) == i32(0));
    assert(second_limit == u16(65000));
    let first_exit = narrow_on_edges(i32(65539), i32(1) == i32(1));
    assert(first_exit == u16(23));
    let second_exit = narrow_on_edges(i32(65539), i32(1) == i32(0));
    assert(second_exit == u16(29));
}
