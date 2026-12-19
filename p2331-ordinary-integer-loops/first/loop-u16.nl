fn main() -> unit {
    let out = loop (i = u16(0)) {
        if (i < u16(3)) {
            continue(i + u16(1));
        } else {
            break i;
        }
    };
    assert(out == u16(3));
    unit
}
