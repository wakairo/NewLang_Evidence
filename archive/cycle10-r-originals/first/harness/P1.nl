fn id(x: u8) -> u8 {
    x
}
fn main() -> unit {
    let x = id(u8(3));
    assert(x == u8(4));
    unit
}
