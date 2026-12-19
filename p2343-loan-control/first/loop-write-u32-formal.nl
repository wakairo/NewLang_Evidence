fn count(input: Array<u8,4>, limit: u32, switch: u8) -> u32 {
    loan_write(input) { |root|
let s = array_span(root);
loop (i = u32(0)) {
    if (i < limit) { continue(i + u32(1)); } else { break i; }
}
}
}
fn main() -> unit {
    let observed0 = count(Array<u8,4>{u8(19), u8(37), u8(73), u8(81)}, u32(0), u8(1));
    assert(observed0 == u32(0));
    let observed1 = count(Array<u8,4>{u8(19), u8(37), u8(73), u8(81)}, u32(5), u8(1));
    assert(observed1 == u32(5));
    let observed2 = count(Array<u8,4>{u8(19), u8(37), u8(73), u8(81)}, u32(6), u8(0));
    assert(observed2 == u32(6));
    unit
}
