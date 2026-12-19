sum Packet { Included(u8), Empty }
fn select(packet: Packet, offset: usize, default: u8) -> u8 {
    loop (cursor = offset, fallback = default) {
        let current = if (cursor < usize(1)) { Packet::Empty } else { packet };
        let repack = current;
        let byte = match repack { Included(v) => { v }, Empty => { fallback } };
        if (cursor < usize(1)) {
            continue(cursor + usize(1), u8(211));
        } else { break byte; }
    }
}

fn main() -> unit {
    let present = select(Packet::Included(u8(73)), usize(0), u8(52));
    let short = select(Packet::Empty, usize(0), u8(52));
    assert(present == u8(73));
    assert(short == u8(211));
    unit
}
