fn wire(p: u8) -> u8 {
    if (p < u8(10)) { let q = p + u8(1); q } else { p }
}
fn main() -> unit {
    let key = u8(1);
    let input = if (key < u8(2)) { u8(5) } else { u8(6) };
    let size = wire(input);
    assert(size == u8(6)); let queue = if (size < u8(8)) { u8(7) } else { u8(9) };
    unit
}
