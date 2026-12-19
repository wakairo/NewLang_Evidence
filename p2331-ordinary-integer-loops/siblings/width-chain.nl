fn stepped(n: u8) -> u32 {
    let out = loop (i = u32(n)) {
        if (i < u32(256)) { continue(u32(u16(n)) + u32(1)); }
        else { break i; }
    };
    out
}
fn main() -> unit {
    let result = stepped(u8(255));
    assert(result == u32(256));
    unit
}
