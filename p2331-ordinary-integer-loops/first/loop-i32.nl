fn main() -> unit {
    let out = loop (i = i32(0)) {
        if (i < i32(3)) {
            continue(i + i32(1));
        } else {
            break i;
        }
    };
    assert(out == i32(3));
    unit
}
