fn main() -> unit {
    let final = loop (value = usize(0)) {
        if (value == usize(0)) {
            continue(usize(18446744073709551615));
        } else {
            break value + usize(1);
        }
    };
    assert(final == usize(3));
    unit
}
