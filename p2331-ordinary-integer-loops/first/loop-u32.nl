fn main() -> unit {
    let out = loop (i = u32(0)) {
        if (i < u32(3)) {
            continue(i + u32(1));
        } else {
            break i;
        }
    };
    assert(out == u32(3));
    unit
}
