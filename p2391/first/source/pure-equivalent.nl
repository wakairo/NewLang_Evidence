fn half(x: u8) -> u8 { x / u8(2) }
sum Pick { Missing, Present(u8) }
fn compute(x: u8) -> u8 {
    let limit = u8(usize(40) + usize(2));
    match Pick::Present(half(x)) {
        Missing => { u8(0) },
        Present(v) => { if (v < limit) { v } else { limit } },
    }
}
fn main() -> unit {
    let observed = compute(u8(40));
    assert(observed == u8(20));
}
