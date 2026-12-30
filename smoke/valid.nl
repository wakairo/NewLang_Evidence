fn add_two(n: u8) -> u8 {
    if (n <= u8(253)) { n + u8(2) } else { n }
}
fn main() -> unit {
    let first = add_two(u8(40));
    let second = add_two(u8(255));
    assert(first == u8(42));
    assert(second == u8(255));
}
