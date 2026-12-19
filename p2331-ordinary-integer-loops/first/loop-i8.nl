fn main() -> unit {
    let out = loop (i = i8(0)) {
        if (i < i8(3)) {
            continue(i + i8(1));
        } else {
            break i;
        }
    };
    assert(out == i8(3));
    unit
}
