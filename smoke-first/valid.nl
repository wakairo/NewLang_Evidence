fn add_two(n: u8) -> u8 {
    if (n <= u8(253)) { n + u8(2) } else { n }
}
fn main() -> unit {
    assert(add_two(u8(40)) == u8(42));
    assert(add_two(u8(255)) == u8(255));
}
