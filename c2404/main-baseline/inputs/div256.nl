fn g(a: u16) -> u8 { u8(a / u16(256)) }
fn main() -> unit { assert(g(u16(65535)) == u8(255)); unit }
