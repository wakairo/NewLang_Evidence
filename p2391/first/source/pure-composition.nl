sum Pick { Missing, Present(u8) }
fn half(x: u8) -> u8 { x / u8(2) }
fn compute(x: u8) -> u8 {
    match Pick::Present(half(x)) {
        Missing => { u8(0) },
        Present(v) => { v + u8(usize(40) + usize(2)) },
    }
}
fn main() -> unit {
    let observed = compute(u8(40));
    assert(observed == u8(62));
}
