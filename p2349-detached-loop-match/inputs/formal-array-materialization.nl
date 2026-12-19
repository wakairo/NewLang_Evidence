fn formal_byte(cell: Array<u8,1>) -> u8 { u8(137) }
fn main() -> unit {
    let cell = Array<u8,1>{u8(137)};
    let answer = formal_byte(cell);
    assert(answer == u8(137));
}
