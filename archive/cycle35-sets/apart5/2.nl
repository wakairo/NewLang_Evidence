struct Packet<T> { tag: u8, data: T }
struct Capture { contents: Packet<byte> }
fn relay(input: Packet<byte>) -> Capture {
    let current = input@data;
    let tag = input@tag;
    Capture { contents: Packet<byte> { tag: tag, data: current } }
}
fn main() -> unit { let z = relay(Packet<byte> { tag: u8(1), data: byte(u8(7)) }); unit }
