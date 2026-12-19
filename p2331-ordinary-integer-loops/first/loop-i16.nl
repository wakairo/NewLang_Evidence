fn main() -> unit {
    let out = loop (i = i16(0)) {
        if (i < i16(3)) {
            continue(i + i16(1));
        } else {
            break i;
        }
    };
    assert(out == i16(3));
    unit
}
