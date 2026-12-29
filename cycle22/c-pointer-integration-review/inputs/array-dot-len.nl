fn main() -> unit {
    let x = Array<u8,2>{u8(1), u8(2)};
    let n = x.len;
    assert(n == usize(2));
}
