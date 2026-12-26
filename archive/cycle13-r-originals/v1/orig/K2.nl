fn pass(x: u8) -> u8 {
    x
}

fn main() -> unit {
    let r = pass(u8(3));
    assert(r == u8(4));
    unit
}
