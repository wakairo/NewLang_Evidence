fn main() -> unit {
    let out = loop (i = i64(0)) {
        if (i < i64(3)) {
            continue(i + i64(1));
        } else {
            break i;
        }
    };
    assert(out == i64(3));
    unit
}
