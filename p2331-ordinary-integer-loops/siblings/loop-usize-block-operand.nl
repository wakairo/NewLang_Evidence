fn main() -> unit {
    let out = loop (i = usize(0)) {
        if (i < usize(3)) {
            continue({ i } + usize(1));
        } else {
            break i;
        }
    };
    assert(out == usize(3));
    unit
}
