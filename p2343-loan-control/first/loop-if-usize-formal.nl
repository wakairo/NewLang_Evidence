fn count(limit: usize, switch: u8) -> usize {
    if (switch == u8(1)) {
loop (i = usize(0)) {
    if (i < limit) { continue(i + usize(1)); } else { break i; }
}
} else { usize(0) }
}
fn main() -> unit {
    let observed0 = count(usize(0), u8(1));
    assert(observed0 == usize(0));
    let observed1 = count(usize(5), u8(1));
    assert(observed1 == usize(5));
    let observed2 = count(usize(6), u8(0));
    assert(observed2 == usize(0));
    unit
}
