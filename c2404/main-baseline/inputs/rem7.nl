fn g(a: u8) -> u8 { u8(u32(a) % u32(7)) }
fn main() -> unit { assert(g(u8(9)) == u8(2)); unit }
