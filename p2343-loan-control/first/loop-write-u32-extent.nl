fn count(input: Array<u8,4>) -> u32 {
    loan_write(input) { |root|
        let s = array_span(root);
        let limit = u32(len(s));
        loop (i = u32(0)) {
    if (i < limit) { continue(i + u32(1)); } else { break i; }
}
    }
}
fn main() -> unit {
    let observed0 = count(Array<u8,4>{u8(19), u8(37), u8(73), u8(81)});
    assert(observed0 == u32(4));
    unit
}
