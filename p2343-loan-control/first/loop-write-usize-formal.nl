fn count(input: Array<u8,4>, limit: usize, switch: u8) -> usize {
    loan_write(input) { |root|
let s = array_span(root);
loop (i = usize(0)) {
    if (i < limit) { continue(i + usize(1)); } else { break i; }
}
}
}
fn main() -> unit {
    let observed0 = count(Array<u8,4>{u8(19), u8(37), u8(73), u8(81)}, usize(0), u8(1));
    assert(observed0 == usize(0));
    let observed1 = count(Array<u8,4>{u8(19), u8(37), u8(73), u8(81)}, usize(5), u8(1));
    assert(observed1 == usize(5));
    let observed2 = count(Array<u8,4>{u8(19), u8(37), u8(73), u8(81)}, usize(6), u8(0));
    assert(observed2 == usize(6));
    unit
}
