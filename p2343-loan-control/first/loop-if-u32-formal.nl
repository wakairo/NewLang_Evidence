fn count(limit: u32, switch: u8) -> u32 {
    if (switch == u8(1)) {
loop (i = u32(0)) {
    if (i < limit) { continue(i + u32(1)); } else { break i; }
}
} else { u32(0) }
}
fn main() -> unit {
    let observed0 = count(u32(0), u8(1));
    assert(observed0 == u32(0));
    let observed1 = count(u32(5), u8(1));
    assert(observed1 == u32(5));
    let observed2 = count(u32(6), u8(0));
    assert(observed2 == u32(0));
    unit
}
