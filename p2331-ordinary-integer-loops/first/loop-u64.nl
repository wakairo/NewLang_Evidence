fn main() -> unit {
    let out = loop (i = u64(0)) {
        if (i < u64(3)) {
            continue(i + u64(1));
        } else {
            break i;
        }
    };
    assert(out == u64(3));
    unit
}
