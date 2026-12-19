fn widen(input: Array<u8,4>, value: u8, switch: u8) -> usize {
    loan_write(input) { |root|
let s = array_span(root);
usize(value)
}
}
fn main() -> unit {
    let observed0 = widen(Array<u8,4>{u8(19), u8(37), u8(73), u8(81)}, u8(255), u8(1));
    assert(observed0 == usize(255));
    let observed1 = widen(Array<u8,4>{u8(19), u8(37), u8(73), u8(81)}, u8(37), u8(0));
    assert(observed1 == usize(37));
    unit
}
