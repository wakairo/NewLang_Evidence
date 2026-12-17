fn choose(observed: u8) -> usize {
    loop () {
        if (observed == u8(7)) { return usize(10); } else { continue(); };
    }
}
fn main() -> unit {
    let value = choose(u8(7));
    assert(value == usize(10));
    unit
}
