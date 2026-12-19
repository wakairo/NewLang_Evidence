fn local_byte() -> u8 {
    let cell = Array<u8,1>{u8(137)};
    u8(137)
}
fn main() -> unit {
    let answer = local_byte();
    assert(answer == u8(137));
}
