fn count(input: Array<u8,4>) -> usize {
    loan_write(input) { |root|
        let s = array_span(root);
        let limit = len(s);
        loop (i = usize(0)) {
    if (i < limit) { continue(i + usize(1)); } else { break i; }
}
    }
}
fn main() -> unit {
    let observed0 = count(Array<u8,4>{u8(19), u8(37), u8(73), u8(81)});
    assert(observed0 == usize(4));
    unit
}
