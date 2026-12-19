fn widen(value: u8, switch: u8) -> usize {
    usize(value)
}
fn main() -> unit {
    let observed0 = widen(u8(255), u8(1));
    assert(observed0 == usize(255));
    let observed1 = widen(u8(37), u8(0));
    assert(observed1 == usize(37));
    unit
}
